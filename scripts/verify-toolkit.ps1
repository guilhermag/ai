param([string]$ToolkitRoot = (Join-Path $PSScriptRoot '..'))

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
        }
        $values.Add($key, $value)
    }
    return $values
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

    $check = 3
    $skills = @(foreach ($directory in @('antigravity/skills', 'shared/skills')) {
        $folders = @(Get-ChildItem -LiteralPath (Join-Path $root $directory) -Directory -Force)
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
    $readme = [IO.File]::ReadAllText((Join-Path $root 'README.md'))
    foreach ($skill in $skills) {
        $slug = [char]96 + $skill.Name + [char]96
        if (!$readme.Contains($slug)) { throw "Missing README slug: $($skill.Name)" }
    }
    Write-CheckOK 'README skill slugs'

    $check = 6
    $codex = [IO.File]::ReadAllText((Join-Path $root 'codex/instructions/AGENTS.md'))
    $claude = [IO.File]::ReadAllText((Join-Path $root 'claude/instructions/CLAUDE.md'))
    $codex = ($codex -creplace '\r\n', "`n").Replace('.codex/ai-toolkit/local.yaml', '<LOCAL_YAML>')
    $claude = ($claude -creplace '\r\n', "`n").Replace('.claude/ai-toolkit/local.yaml', '<LOCAL_YAML>')
    if ($codex -cne $claude) { throw 'AGENTS.md and CLAUDE.md differ beyond the local.yaml path' }
    $gemini = [IO.File]::ReadAllText((Join-Path $root 'antigravity/GEMINI.md'))
    $gemini = ($gemini -creplace '\r\n', "`n").Replace('.gemini/config/ai-toolkit/local.yaml', '<LOCAL_YAML>')
    foreach ($heading in @('Git Commits and Pull Requests', 'Personal AI Toolkit')) {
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
    exit 0
} catch {
    [Console]::Error.WriteLine("[CHECK $check] [FAIL] $($_.Exception.Message)")
    exit 1
}
