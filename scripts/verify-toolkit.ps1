param(
    [string]$ToolkitRoot = (Join-Path $PSScriptRoot '..'),
    [switch]$Doctor,
    [string]$HomeDir = $HOME
)

$ErrorActionPreference = 'Stop'
$OutputEncoding = [Text.UTF8Encoding]::new($false)
$check = 1

function Write-CheckOK([string]$Message) {
    Write-Output "[CHECK $check] [OK] $Message"
}

# Read only the toolkit's supported single-line scalar mappings.
function Read-Mapping([string[]]$Lines, [string]$EntryPattern) {
    $values = [System.Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($line in $Lines) {
        if ($line -cmatch '^\s*(#|$)') { continue }
        if ($line -cnotmatch $EntryPattern) { throw "Invalid mapping entry: $line" }
        $key = $Matches[1]
        $value = $Matches[2].Trim()
        if ($values.ContainsKey($key)) { throw "Duplicate key: $key" }
        if ($value -cmatch '^["'']') {
            if ($value.Length -lt 2 -or $value[0] -cne $value[$value.Length - 1]) {
                throw "Unbalanced scalar quotes: $key"
            }
            $value = $value.Substring(1, $value.Length - 2)
        } elseif ($value -cmatch '["'']$|^([|>\[\{\]&*!]|-\s)') {
            throw "Unsupported scalar: $key"
        } elseif ($value -cmatch ':\s|:$') {
            throw "Unquoted colon in scalar (wrap value in quotes): $key"
        }
        $values.Add($key, $value)
    }
    return $values
}

# Validate a single-line scalar from an Orca profile file.
function Read-OrcaScalar([string]$Key, [string]$Value) {
    if ($Value -cmatch '^["'']') {
        if ($Value.Length -lt 2 -or $Value[0] -cne $Value[$Value.Length - 1]) {
            throw "Unbalanced scalar quotes: $Key"
        }
        $Value = $Value.Substring(1, $Value.Length - 2)
    } elseif ($Value -cmatch '["'']$|^([|>\[\{\]&*!]|-\s)') {
        throw "Unsupported scalar: $Key"
    } elseif ($Value -cmatch ':\s|:$') {
        throw "Unquoted colon in scalar (wrap value in quotes): $Key"
    }
    if ($Value.Length -eq 0) { throw "Empty scalar: $Key" }
    return $Value
}

# Validate the constrained nested YAML used by config/orca-profiles*.yaml.
function Assert-OrcaProfileFile([string]$Path, [string]$Label, [bool]$RequireComplete) {
    $allowedProfiles = @('barato', 'default', 'critico')
    $allowedRoles = @('planner', 'plan_review', 'execution', 'impl_review')
    $allowedFields = @('mode', 'agent', 'model', 'effort', 'command')
    $profiles = @{}
    $profileCount = 0
    $section = $false
    $currentProfile = $null
    $currentRole = $null
    $lineNumber = 0
    foreach ($raw in [IO.File]::ReadAllLines($Path)) {
        $lineNumber++
        if ($raw -cmatch '^\s*(#|$)') { continue }
        if ($raw.Contains("`t")) { throw "${Label}:$lineNumber`: tab indentation is not allowed" }
        $indent = $raw.Length - $raw.TrimStart(' ').Length
        $content = $raw.Substring($indent)
        $colon = $content.IndexOf(':')
        if ($colon -lt 1) { throw "${Label}:$lineNumber`: missing ':' separator" }
        $key = $content.Substring(0, $colon).Trim()
        $value = $content.Substring($colon + 1).Trim()
        if ($key -cnotmatch '^[A-Za-z0-9_-]+$') { throw "${Label}:$lineNumber`: invalid key: $key" }
        switch ($indent) {
            0 {
                if ($key -cne 'profiles' -or $value.Length -ne 0) { throw "${Label}:$lineNumber`: expected 'profiles:' at the top level" }
                if ($section) { throw "${Label}:$lineNumber`: duplicate profiles section" }
                $section = $true
            }
            2 {
                if (!$section) { throw "${Label}:$lineNumber`: profile outside the profiles section" }
                if ($value.Length -ne 0) { throw "${Label}:$lineNumber`: profile '$key' must not have a scalar value" }
                if ($RequireComplete -and ($allowedProfiles -cnotcontains $key)) { throw "${Label}:$lineNumber`: unknown profile: $key" }
                if ($profiles.ContainsKey($key)) { throw "${Label}:$lineNumber`: duplicate profile: $key" }
                $profiles[$key] = @{}
                $profileCount++
                $currentProfile = $key
                $currentRole = $null
            }
            4 {
                if (!$currentProfile) { throw "${Label}:$lineNumber`: role outside a profile" }
                if ($value.Length -ne 0) { throw "${Label}:$lineNumber`: role '$key' must not have a scalar value" }
                if ($allowedRoles -cnotcontains $key) { throw "${Label}:$lineNumber`: unknown role: $key" }
                if ($profiles[$currentProfile].ContainsKey($key)) { throw "${Label}:$lineNumber`: duplicate role: $key" }
                $profiles[$currentProfile][$key] = @{}
                $currentRole = $key
            }
            6 {
                if (!$currentRole) { throw "${Label}:$lineNumber`: field outside a role" }
                if ($allowedFields -cnotcontains $key) { throw "${Label}:$lineNumber`: unknown field: $key" }
                if ($profiles[$currentProfile][$currentRole].ContainsKey($key)) { throw "${Label}:$lineNumber`: duplicate field: $key" }
                $profiles[$currentProfile][$currentRole][$key] = Read-OrcaScalar $key $value
            }
            default { throw "${Label}:$lineNumber`: invalid indentation" }
        }
    }
    if (!$section) { throw "${Label}: missing profiles section" }
    if ($profileCount -eq 0) { throw "${Label}: missing or empty profiles" }
    foreach ($profileName in @($profiles.Keys)) {
        $roles = $profiles[$profileName]
        if ($roles.Count -eq 0) { throw "${Label}: profile '$profileName' has no roles" }
        foreach ($roleName in @($roles.Keys)) {
            $fields = $roles[$roleName]
            $where = "${Label}, profile '$profileName', role '$roleName'"
            if ($fields.Count -eq 0) { throw "${where}: no fields" }
            if (!$fields.ContainsKey('mode')) { throw "${where}: missing mode" }
            $mode = $fields['mode']
            if (@('orca', 'command', 'manual') -cnotcontains $mode) { throw "${where}: unsupported mode: $mode" }
            if ($mode -ceq 'orca') {
                if (!$fields.ContainsKey('agent')) { throw "${where}: mode orca requires agent" }
                if ($fields.ContainsKey('command')) { throw "${where}: mode orca forbids command" }
                if ($fields.ContainsKey('effort') -and !$fields.ContainsKey('model')) { throw "${where}: effort requires model" }
            } elseif ($mode -ceq 'command') {
                if (!$fields.ContainsKey('command')) { throw "${where}: mode command requires command" }
                foreach ($forbidden in @('agent', 'model', 'effort')) {
                    if ($fields.ContainsKey($forbidden)) { throw "${where}: mode command forbids $forbidden" }
                }
            } else {
                foreach ($forbidden in @('agent', 'model', 'effort', 'command')) {
                    if ($fields.ContainsKey($forbidden)) { throw "${where}: mode manual forbids $forbidden" }
                }
            }
        }
        if ($RequireComplete) {
            foreach ($requiredRole in @('planner', 'plan_review', 'execution', 'impl_review')) {
                if (!$roles.ContainsKey($requiredRole)) { throw "${Label}: profile '$profileName' is missing required role: $requiredRole" }
            }
        }
    }
    if ($RequireComplete) {
        foreach ($requiredProfile in @('barato', 'default', 'critico')) {
            if (!$profiles.ContainsKey($requiredProfile)) { throw "${Label}: missing required profile: $requiredProfile" }
        }
    }
}

function Test-OrcaProfiles([string]$Root) {
    $example = Join-Path $Root 'config/orca-profiles.example.yaml'
    if (!(Test-Path -LiteralPath $example -PathType Leaf)) { throw 'Missing file: config/orca-profiles.example.yaml' }
    Assert-OrcaProfileFile $example 'config/orca-profiles.example.yaml' $true
    $optional = Join-Path $Root 'config/orca-profiles.yaml'
    if (Test-Path -LiteralPath $optional -PathType Leaf) {
        Assert-OrcaProfileFile $optional 'config/orca-profiles.yaml' $false
    }
}

function Normalize-WinPath([string]$Path) {
    if ([string]::IsNullOrWhiteSpace($Path)) { return $null }
    try {
        $clean = $Path.Trim()
        $clean = $clean -replace '^\\\\\?\\|^\\\?\?\\', ''
        $clean = $clean.Replace('/', '\')
        if ([string]::IsNullOrWhiteSpace($clean) -or ![IO.Path]::IsPathRooted($clean)) { return $null }
        return [IO.Path]::GetFullPath($clean).TrimEnd('\').ToLowerInvariant()
    } catch { return $null }
}

function Resolve-LinkTarget([IO.FileSystemInfo]$Item, [string]$LinkPath) {
    if (!$Item) { return $null }
    try {
        $target = [string]($Item.Target | Select-Object -First 1)
        if ([string]::IsNullOrWhiteSpace($target)) { return $null }
        $target = $target -replace '^\\\\\?\\|^\\\?\?\\', ''
        if (![IO.Path]::IsPathRooted($target)) {
            $target = Join-Path (Split-Path -Parent $LinkPath) $target
        }
        return [IO.Path]::GetFullPath($target)
    } catch { return $null }
}

function Resolve-Template([string]$Path) {
    if ([string]::IsNullOrWhiteSpace($Path) -or $Path -cmatch '^/|[\\:]') {
        throw "Expected repository-relative template path: $Path"
    }
    $pathStack = [System.Collections.Generic.Stack[string]]::new()
    foreach ($part in ($Path -split '/')) {
        if ($part -eq '' -or $part -eq '.') { continue }
        if ($part -eq '..') {
            if (!$pathStack.Count) { throw "Template escapes toolkit: $Path" }
            [void]$pathStack.Pop()
        } else {
            $pathStack.Push($part)
        }
    }
    $parts = $pathStack.ToArray()
    [array]::Reverse($parts)
    $resolved = $root
    foreach ($part in $parts) {
        $resolved = Join-Path $resolved $part
        if (!(Test-Path -LiteralPath $resolved)) { throw "Cannot resolve template: $Path" }
        $item = Get-Item -LiteralPath $resolved -Force
        # PowerShell 5.1 cannot canonically resolve every reparse point.
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Template path crosses a link: $Path"
        }
    }
    if (!(Test-Path -LiteralPath $resolved -PathType Leaf)) {
        throw "Expected a template file inside the toolkit: $Path"
    }
}

try {
    $root = (Get-Item -LiteralPath $ToolkitRoot).FullName
    $externalSkills = @('orca-cli', 'orchestration')
    $essential = @('config/defaults.yaml', 'shared/contracts/antigravity-codex-handoff.md',
        'antigravity/GEMINI.md', 'codex/instructions/AGENTS.md', 'claude/instructions/CLAUDE.md',
        'README.md', '.gitattributes')
    foreach ($file in $essential) {
        if (!(Test-Path -LiteralPath (Join-Path $root $file) -PathType Leaf)) { throw "Missing file: $file" }
    }
    Write-CheckOK 'Essential files'

    $check = 2
    $section = $false
    $entries = @(foreach ($line in [IO.File]::ReadAllLines((Join-Path $root 'config/defaults.yaml'))) {
        if ($line -cmatch '^templates:\s*$') {
            if ($section) { throw 'Duplicate templates section' }
            $section = $true
            continue
        }
        if (!$section) { continue }
        if ($line -cmatch '^\S' -and $line -cnotmatch '^#') { break }
        $line
    })
    $templates = Read-Mapping $entries '^  ([a-zA-Z0-9_]+):\s*(.*)$'
    if (!$templates.Count) { throw 'Missing or empty templates section' }
    foreach ($path in $templates.Values) { Resolve-Template $path }
    Write-CheckOK 'Template files'

    Test-OrcaProfiles $root
    Write-CheckOK 'Orca profile schema'

    $check = 3
    $skills = @(foreach ($directory in @('shared/skills')) {
        $folders = @(Get-ChildItem -LiteralPath (Join-Path $root $directory) -Directory -Force | Where-Object { (-not $_.LinkType) -and (-not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)) -and ($externalSkills -notcontains $_.Name) })
        if (!$folders.Count) { throw "No skills found in $directory" }
        foreach ($folder in $folders) {
            $path = Join-Path $folder.FullName 'SKILL.md'
            try {
                $lines = [IO.File]::ReadAllLines($path)
                $end = [array]::IndexOf($lines, '---', 1)
                if ($lines[0] -cne '---' -or $end -lt 2) { throw 'Missing or incomplete frontmatter' }
                $metadata = Read-Mapping $lines[1..($end - 1)] '^([a-zA-Z0-9_-]+):\s*(.*)$'
                if (!$metadata.ContainsKey('name') -or $metadata['name'] -cne $folder.Name) {
                    throw "name must match directory $($folder.Name)"
                }
                if (!$metadata.ContainsKey('description') -or [string]::IsNullOrWhiteSpace($metadata['description'])) {
                    throw 'Missing or empty description'
                }
            } catch { throw "${path}: $($_.Exception.Message)" }
            $folder
        }
    })
    Write-CheckOK "Frontmatter ($($skills.Count) skills)"

    $check = 4
    foreach ($skill in $skills) {
        $path = Join-Path $skill.FullName 'SKILL.md'
        $guardrails = $list = $false
        foreach ($line in [IO.File]::ReadLines($path)) {
            if ($line -cmatch '^##\s') {
                $guardrails = $line -cmatch '^## Guardrails\s*$'
                $list = $false
            } elseif ($guardrails -and $line -cmatch '^\s*Do not:\s*$') {
                $list = $true
            } elseif ($list -and $line -cmatch '^-\s+') {
                if ($line -match '^-\s+(do not|always)\s') { throw "Inverted Guardrails bullet: $path" }
            } elseif ($list -and $line -cmatch '^\S') {
                $list = $false
            }
        }
    }
    Write-CheckOK 'Guardrails'

    $check = 5
    $docsEn = Join-Path $root 'docs/en'
    $docsPt = Join-Path $root 'docs/pt-BR'
    $guides = @('workflows.md', 'artifacts-and-skills.md', 'orca-integration.md',
        'bootstrap-and-homologation.md', 'principles-and-antipatterns.md')
    if (!(Test-Path -LiteralPath $docsEn -PathType Container)) { throw 'Missing directory: docs/en' }
    if (!(Test-Path -LiteralPath $docsPt -PathType Container)) { throw 'Missing directory: docs/pt-BR' }
    if (!(Test-Path -LiteralPath (Join-Path $docsPt 'README.md') -PathType Leaf)) { throw 'Missing file: docs/pt-BR/README.md' }
    foreach ($guide in $guides) {
        foreach ($pair in @(@{ Dir = $docsEn; Label = 'docs/en' }, @{ Dir = $docsPt; Label = 'docs/pt-BR' })) {
            $path = Join-Path $pair.Dir $guide
            if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing file: $($pair.Label)/$guide" }
        }
    }
    foreach ($entry in @(Get-ChildItem -LiteralPath $docsEn -Force)) {
        if ($entry.PSIsContainer) { throw "Unexpected directory in docs/en: $($entry.Name)" }
        if ($guides -cnotcontains $entry.Name) { throw "Unexpected file in docs/en: $($entry.Name)" }
    }
    foreach ($entry in @(Get-ChildItem -LiteralPath $docsPt -Force)) {
        if ($entry.PSIsContainer) { throw "Unexpected directory in docs/pt-BR: $($entry.Name)" }
        if (($guides -cnotcontains $entry.Name) -and ($entry.Name -cne 'README.md')) {
            throw "Unexpected file in docs/pt-BR: $($entry.Name)"
        }
    }
    $enSkills = [IO.File]::ReadAllText((Join-Path $docsEn 'artifacts-and-skills.md'))
    $ptSkills = [IO.File]::ReadAllText((Join-Path $docsPt 'artifacts-and-skills.md'))
    foreach ($skill in $skills) {
        $slug = [char]96 + $skill.Name + [char]96
        if (!$enSkills.Contains($slug)) { throw "Missing docs/en slug: $($skill.Name)" }
        if (!$ptSkills.Contains($slug)) { throw "Missing docs/pt-BR slug: $($skill.Name)" }
    }
    $readme = [IO.File]::ReadAllText((Join-Path $root 'README.md'))
    $ptReadme = [IO.File]::ReadAllText((Join-Path $docsPt 'README.md'))
    if (!$readme.Contains('(docs/pt-BR/README.md)')) { throw 'README.md is missing the docs/pt-BR/README.md link' }
    if (!$ptReadme.Contains('(../../README.md)')) { throw 'docs/pt-BR/README.md is missing the ../../README.md link' }
    foreach ($guide in $guides) {
        if (!$readme.Contains("(docs/en/$guide)")) { throw "README.md is missing the docs/en/$guide link" }
        if (!$ptReadme.Contains("(./$guide)") -and !$ptReadme.Contains("($guide)")) {
            throw "docs/pt-BR/README.md is missing the $guide link"
        }
    }
    Write-CheckOK 'Docs structure, parity, and skill slugs'

    $check = 6
    $codex = [IO.File]::ReadAllText((Join-Path $root 'codex/instructions/AGENTS.md'))
    $claude = [IO.File]::ReadAllText((Join-Path $root 'claude/instructions/CLAUDE.md'))
    $codex = ($codex -creplace '\r\n', "`n").Replace('.codex/ai-toolkit/local.yaml', '<LOCAL_YAML>')
    $claude = ($claude -creplace '\r\n', "`n").Replace('.claude/ai-toolkit/local.yaml', '<LOCAL_YAML>')
    if ($codex -cne $claude) { throw 'AGENTS.md and CLAUDE.md differ beyond the local.yaml path' }
    $gemini = [IO.File]::ReadAllText((Join-Path $root 'antigravity/GEMINI.md'))
    $gemini = ($gemini -creplace '\r\n', "`n").Replace('.gemini/config/ai-toolkit/local.yaml', '<LOCAL_YAML>')
    foreach ($heading in @('Git Commits and Pull Requests', 'Personal AI Toolkit', 'Program Authorization')) {
        $pattern = '(?ms)^## ' + [regex]::Escape($heading) + '\n.*?(?=^## |\z)'
        $sections = @(foreach ($document in @(
            @{ Name = 'AGENTS.md'; Text = $codex },
            @{ Name = 'CLAUDE.md'; Text = $claude },
            @{ Name = 'GEMINI.md'; Text = $gemini }
        )) {
            $matches = [regex]::Matches($document.Text, $pattern)
            if ($matches.Count -ne 1) { throw "Expected exactly one section '## $heading' in $($document.Name)" }
            $matches[0].Value.TrimEnd("`n")
        })
        if ($sections[0] -cne $sections[1] -or $sections[0] -cne $sections[2]) {
            throw "Shared section '## $heading' differs between GEMINI.md, AGENTS.md and CLAUDE.md"
        }
    }
    Write-CheckOK 'Executor symmetry and shared Antigravity sections'

    $check = 7
    $attributes = [IO.File]::ReadAllLines((Join-Path $root '.gitattributes'))
    if ($attributes -cnotcontains '*.sh text eol=lf') { throw 'Missing *.sh text eol=lf rule' }
    $bash = Get-Command bash -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($bash) {
        Write-Output "[CHECK 7] Bash parser: $($bash.Source) (stdin)"
    } else {
        Write-Output '[CHECK 7] [SKIP] Bash parser unavailable'
    }
    Write-Output "[CHECK 7] PowerShell parser: $($PSVersionTable.PSVersion) (ParseFile)"
    foreach ($directory in @('install', 'scripts')) {
        $folder = Join-Path $root $directory
        if (!(Test-Path -LiteralPath $folder -PathType Container)) { continue }
        foreach ($file in Get-ChildItem -LiteralPath $folder -File -Recurse -Force) {
            if ($file.Extension -ceq '.sh') {
                if ([array]::IndexOf([IO.File]::ReadAllBytes($file.FullName), [byte]13) -ge 0) {
                    throw "CR byte in $($file.FullName)"
                }
                if ($bash) {
                    [IO.File]::ReadAllText($file.FullName) | & $bash.Source -n
                    if ($LASTEXITCODE -ne 0) { throw "Bash syntax: $($file.FullName)" }
                }
            } elseif ($file.Extension -ceq '.ps1') {
                $tokens = $errors = $null
                [void][System.Management.Automation.Language.Parser]::ParseFile($file.FullName, [ref]$tokens, [ref]$errors)
                if ($errors.Count) { throw "PowerShell syntax: $($file.FullName): $($errors[0].Message)" }
            }
        }
    }
    Write-CheckOK 'Script line endings and available syntax checks'

    if ($Doctor) {
        $check = 8
        $doctorFailed = 0
        $doctorWarnings = 0

        function Add-DoctorFail([string]$Message) {
            [Console]::Error.WriteLine("[CHECK 8] [FAIL] $Message")
            $script:doctorFailed++
        }

        function Add-DoctorWarn([string]$Message) {
            Write-Output "[CHECK 8] [WARN] $Message"
            $script:doctorWarnings++
        }

        if ([string]::IsNullOrWhiteSpace($HomeDir) -or !(Test-Path -LiteralPath $HomeDir -PathType Container)) {
            throw "Home directory not found: $HomeDir"
        }
        $homeRoot = (Get-Item -LiteralPath $HomeDir -Force).FullName
        $expectedRootNorm = Normalize-WinPath $root
        $sharedSkillsRoot = Join-Path $root 'shared\skills'
        $managedSkills = @(Get-ChildItem -LiteralPath $sharedSkillsRoot -Directory -Force | Where-Object { (-not $_.LinkType) -and (-not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)) -and ($externalSkills -notcontains $_.Name) } | ForEach-Object { $_.Name })

        # 8A - bootstrap local.yaml files
        foreach ($relative in @('.gemini\config\ai-toolkit\local.yaml', '.codex\ai-toolkit\local.yaml', '.claude\ai-toolkit\local.yaml')) {
            $path = Join-Path $homeRoot $relative
            $item = Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
            if (!$item) { Add-DoctorFail "Missing bootstrap file: $path"; continue }
            if ($item.PSIsContainer -or $item.LinkType) { Add-DoctorFail "Bootstrap path is not a regular file: $path"; continue }
            try {
                $mapping = Read-Mapping ([IO.File]::ReadAllLines($path)) '^([a-zA-Z0-9_-]+):\s*(.*)$'
                if (!$mapping.ContainsKey('toolkit_root') -or [string]::IsNullOrWhiteSpace($mapping['toolkit_root'])) {
                    throw 'missing or empty toolkit_root'
                }
                $configured = Normalize-WinPath $mapping['toolkit_root']
                if (!$configured -or $configured -cne $expectedRootNorm) {
                    throw "toolkit_root does not resolve to $root"
                }
            } catch {
                Add-DoctorFail "Invalid bootstrap file: $path ($($_.Exception.Message))"
            }
        }

        # 8B - global instruction links
        foreach ($entry in @(
            @{ Path = '.gemini\GEMINI.md'; Target = 'antigravity\GEMINI.md' },
            @{ Path = '.codex\AGENTS.md'; Target = 'codex\instructions\AGENTS.md' },
            @{ Path = '.claude\CLAUDE.md'; Target = 'claude\instructions\CLAUDE.md' }
        )) {
            $path = Join-Path $homeRoot $entry.Path
            $item = Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
            if (!$item) { Add-DoctorFail "Missing instruction link: $path"; continue }
            if (!$item.LinkType) { Add-DoctorFail "Instruction file is not a link: $path"; continue }
            $resolved = Resolve-LinkTarget $item $path
            if (!$resolved -or !(Test-Path -LiteralPath $resolved -PathType Leaf)) {
                Add-DoctorFail "Dangling instruction link: $path"
                continue
            }
            if ((Normalize-WinPath $resolved) -cne (Normalize-WinPath (Join-Path $root $entry.Target))) {
                Add-DoctorFail "Instruction link target mismatch: $path -> $resolved"
            }
        }

        # 8C - Antigravity directory-level skills link
        $geminiSkills = Join-Path $homeRoot '.gemini\config\skills'
        $item = Get-Item -LiteralPath $geminiSkills -Force -ErrorAction SilentlyContinue
        if (!$item) {
            Add-DoctorFail "Missing Antigravity skills link: $geminiSkills"
        } elseif (!$item.LinkType) {
            Add-DoctorFail "Antigravity skills path must be a directory-level link, not a real directory: $geminiSkills (per-skill links break Antigravity skill discovery; re-run the install script with -Force)"
        } else {
            $resolved = Resolve-LinkTarget $item $geminiSkills
            if (!$resolved -or !(Test-Path -LiteralPath $resolved -PathType Container)) {
                Add-DoctorFail "Dangling Antigravity skills link: $geminiSkills"
            } elseif ((Normalize-WinPath $resolved) -cne (Normalize-WinPath $sharedSkillsRoot)) {
                Add-DoctorFail "Antigravity skills link target mismatch: $geminiSkills -> $resolved"
            }
        }

        # 8D - Codex/Claude real skills directories, per-skill links and dangling links
        foreach ($relative in @('.codex\skills', '.claude\skills')) {
            $skillsDir = Join-Path $homeRoot $relative
            $item = Get-Item -LiteralPath $skillsDir -Force -ErrorAction SilentlyContinue
            if (!$item) { Add-DoctorFail "Missing skills directory: $skillsDir"; continue }
            if ($item.LinkType -or !$item.PSIsContainer) {
                Add-DoctorFail "Skills path is not a real directory: $skillsDir"
                continue
            }
            foreach ($skill in $managedSkills) {
                $linkPath = Join-Path $skillsDir $skill
                $link = Get-Item -LiteralPath $linkPath -Force -ErrorAction SilentlyContinue
                if (!$link) { Add-DoctorFail "Missing skill link: $linkPath"; continue }
                if (!$link.LinkType) { Add-DoctorFail "Skill path is not a link: $linkPath"; continue }
                $resolved = Resolve-LinkTarget $link $linkPath
                if (!$resolved -or !(Test-Path -LiteralPath $resolved -PathType Container)) {
                    Add-DoctorFail "Dangling skill link: $linkPath (re-run install script to prune)"
                    continue
                }
                if ((Normalize-WinPath $resolved) -cne (Normalize-WinPath (Join-Path $sharedSkillsRoot $skill))) {
                    Add-DoctorFail "Skill link target mismatch: $linkPath -> $resolved"
                }
            }
            foreach ($child in @(Get-ChildItem -LiteralPath $skillsDir -Force)) {
                if ($managedSkills -contains $child.Name -or !$child.LinkType) { continue }
                $resolved = Resolve-LinkTarget $child $child.FullName
                if (!$resolved -or !(Test-Path -LiteralPath $resolved)) {
                    Add-DoctorFail "Dangling skill link: $($child.FullName) (re-run install script to prune)"
                }
            }
        }

        # 8E - stale Claude Desktop synced/ copies (warning only)
        $syncedDir = Join-Path $homeRoot '.claude\skills\synced'
        $syncedItem = Get-Item -LiteralPath $syncedDir -Force -ErrorAction SilentlyContinue
        if ($syncedItem -and $syncedItem.PSIsContainer -and !$syncedItem.LinkType) {
            $buckets = @(Get-ChildItem -LiteralPath $syncedDir -Directory -Force -ErrorAction SilentlyContinue |
                Where-Object { !$_.LinkType })
            foreach ($skill in $managedSkills) {
                $source = Join-Path $sharedSkillsRoot "$skill\SKILL.md"
                if (!(Test-Path -LiteralPath $source -PathType Leaf)) { continue }
                $sourceText = ([IO.File]::ReadAllText($source) -creplace '\r\n', "`n")
                $candidates = @()
                $directSkill = Get-Item -LiteralPath (Join-Path $syncedDir $skill) -Force -ErrorAction SilentlyContinue
                if ($directSkill -and $directSkill.PSIsContainer -and !$directSkill.LinkType) {
                    $candidates += (Join-Path $directSkill.FullName 'SKILL.md')
                }
                foreach ($bucket in $buckets) {
                    $bucketedSkill = Get-Item -LiteralPath (Join-Path $bucket.FullName $skill) -Force -ErrorAction SilentlyContinue
                    if ($bucketedSkill -and $bucketedSkill.PSIsContainer -and !$bucketedSkill.LinkType) {
                        $candidates += (Join-Path $bucketedSkill.FullName 'SKILL.md')
                    }
                }
                foreach ($candidate in $candidates) {
                    $candidateItem = Get-Item -LiteralPath $candidate -Force -ErrorAction SilentlyContinue
                    if (!$candidateItem -or $candidateItem.PSIsContainer -or $candidateItem.LinkType) { continue }
                    try {
                        $candidateText = ([IO.File]::ReadAllText($candidate) -creplace '\r\n', "`n")
                        if ($candidateText -cne $sourceText) {
                            Add-DoctorWarn "Stale Claude synced copy differs from toolkit source: $candidate (source: shared/skills/$skill/SKILL.md)"
                        }
                    } catch { }
                }
            }
        }

        if ($doctorFailed -gt 0) { throw "Host doctor found $doctorFailed issue(s)" }
        if ($doctorWarnings -gt 0) {
            Write-CheckOK "Host bootstrap and links ($doctorWarnings warning(s))"
        } else {
            Write-CheckOK 'Host bootstrap and links'
        }
    }
    exit 0
} catch {
    [Console]::Error.WriteLine("[CHECK $check] [FAIL] $($_.Exception.Message)")
    exit 1
}
