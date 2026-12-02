param(
    [string]$ToolkitRoot,
    [switch]$Force
)

$ErrorActionPreference = "Stop"

function Write-Step([string]$Message) {
    Write-Host "[ai-toolkit] $Message"
}

function Resolve-ToolkitRoot {
    param([string]$ExplicitRoot)

    if ($ExplicitRoot) {
        return (Resolve-Path -LiteralPath $ExplicitRoot).Path
    }

    return (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
}

function Assert-Toolkit {
    param([string]$Root)

    $required = @(
        "config\defaults.yaml",
        "antigravity\GEMINI.md",
        "codex\instructions\AGENTS.md",
        "claude\instructions\CLAUDE.md",
        "shared\skills"
    )

    foreach ($relative in $required) {
        $path = Join-Path $Root $relative
        if (-not (Test-Path -LiteralPath $path)) {
            throw "Required toolkit resource not found: $path"
        }
    }
}

function Assert-SymlinkSupport {
    # File symlinks on Windows need Developer Mode or an elevated session.
    $probeTarget = Join-Path $env:TEMP "ai-toolkit-probe-target-$PID"
    $probeLink = Join-Path $env:TEMP "ai-toolkit-probe-link-$PID"
    Set-Content -LiteralPath $probeTarget -Value "probe"
    try {
        New-Item -ItemType SymbolicLink -Path $probeLink -Target $probeTarget -ErrorAction Stop | Out-Null
    } catch {
        throw "Cannot create file symbolic links. Enable Developer Mode (Settings > System > For developers) or run this script from an elevated PowerShell."
    } finally {
        Remove-Item -LiteralPath $probeLink, $probeTarget -Force -ErrorAction SilentlyContinue
    }
}

function Backup-ExistingPath {
    param([string]$Path)

    $timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backup = "$Path.ai-toolkit-backup-$timestamp"
    Move-Item -LiteralPath $Path -Destination $backup
    Write-Step "Existing path moved to: $backup"
}

function Test-LinkMatches {
    param(
        [string]$Path,
        [string]$Target
    )

    # Get-Item -Force also sees broken links, which Test-Path reports as missing.
    $existing = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if (-not $existing -or -not $existing.LinkType) {
        return $false
    }

    $currentTarget = [string]($existing.Target | Select-Object -First 1)
    $normalize = { param($p) ($p -replace "/", "\").TrimEnd("\").ToLowerInvariant() }
    return ((& $normalize $currentTarget) -eq (& $normalize $Target))
}

function Ensure-ManagedLink {
    param(
        [string]$Path,
        [string]$Target,
        [ValidateSet("SymbolicLink", "Junction")]
        [string]$LinkType
    )

    $parent = Split-Path -Parent $Path
    New-Item -ItemType Directory -Force -Path $parent | Out-Null

    if (Test-LinkMatches -Path $Path -Target $Target) {
        Write-Step "Link already configured: $Path"
        return
    }

    $existing = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue

    if ($existing) {
        $isLink = [bool]$existing.LinkType

        if (-not $Force) {
            throw "Path already exists and is not the expected managed link: $Path. Re-run with -Force to back it up and replace it."
        }

        if ($isLink) {
            # Stale link (e.g. toolkit moved): nothing worth backing up.
            $existing.Delete()
            Write-Step "Removed stale link: $Path"
        } else {
            Backup-ExistingPath -Path $Path
        }
    }

    New-Item -ItemType $LinkType -Path $Path -Target $Target | Out-Null
    Write-Step "Created ${LinkType}: ${Path} -> $Target"
}

function Get-ManagedSkills {
    param([string]$SourceDir)

    $externalSkills = @("orca-cli", "orchestration")
    return Get-ChildItem -LiteralPath $SourceDir -Directory | Where-Object {
        (-not $_.LinkType) -and
        (-not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint)) -and
        ($externalSkills -notcontains $_.Name)
    }
}

function Ensure-SkillLinks {
    param(
        [string]$SkillsDir,
        [string]$SourceDir
    )

    # The skills dir is owned by the agent app (.system, plugins, ...), so link each skill individually.
    $existing = Get-Item -LiteralPath $SkillsDir -Force -ErrorAction SilentlyContinue
    if ($existing -and $existing.LinkType) {
        if (-not $Force) {
            throw "Skills path is a link: $SkillsDir. Re-run with -Force to replace it with a real directory."
        }
        $existing.Delete()
    }
    New-Item -ItemType Directory -Force -Path $SkillsDir | Out-Null

    # Prune dangling links left by skills that were renamed/removed or by a moved toolkit.
    foreach ($entry in Get-ChildItem -LiteralPath $SkillsDir -Force | Where-Object { $_.LinkType }) {
        $linkTarget = [string]($entry.Target | Select-Object -First 1)
        if ($linkTarget -and -not (Test-Path -LiteralPath $linkTarget)) {
            $entry.Delete()
            Write-Step "Removed dangling skill link: $($entry.FullName)"
        }
    }

    foreach ($skill in Get-ManagedSkills -SourceDir $SourceDir) {
        Ensure-ManagedLink `
            -Path (Join-Path $SkillsDir $skill.Name) `
            -Target $skill.FullName `
            -LinkType "Junction"
    }
}

function Write-LocalYaml {
    param(
        [string]$Path,
        [string]$Root
    )

    $parent = Split-Path -Parent $Path
    New-Item -ItemType Directory -Force -Path $parent | Out-Null

    $yamlRoot = $Root.Replace("\", "/")
    $content = "toolkit_root: `"$yamlRoot`"`n"

    if (Test-Path -LiteralPath $Path) {
        $current = Get-Content -LiteralPath $Path -Raw
        if ($current -eq $content) {
            Write-Step "Bootstrap already configured: $Path"
            return
        }

        if (-not $Force) {
            throw "Bootstrap file already exists with different content: $Path. Re-run with -Force to back it up and replace it."
        }

        Backup-ExistingPath -Path $Path
    }

    # [IO.File] keeps this compatible with Windows PowerShell 5.1 (no utf8NoBOM encoding there).
    [System.IO.File]::WriteAllText($Path, $content, (New-Object System.Text.UTF8Encoding($false)))
    Write-Step "Wrote bootstrap: $Path"
}

$root = Resolve-ToolkitRoot -ExplicitRoot $ToolkitRoot
Assert-Toolkit -Root $root

Write-Step "Toolkit root: $root"

$geminiRoot = Join-Path $HOME ".gemini"
$codexRoot = Join-Path $HOME ".codex"
$claudeRoot = Join-Path $HOME ".claude"

$fileLinks = @(
    @{ Path = (Join-Path $geminiRoot "GEMINI.md"); Target = (Join-Path $root "antigravity\GEMINI.md") },
    @{ Path = (Join-Path $codexRoot "AGENTS.md"); Target = (Join-Path $root "codex\instructions\AGENTS.md") },
    @{ Path = (Join-Path $claudeRoot "CLAUDE.md"); Target = (Join-Path $root "claude\instructions\CLAUDE.md") }
)
if ($fileLinks | Where-Object { -not (Test-LinkMatches -Path $_.Path -Target $_.Target) }) {
    Assert-SymlinkSupport
}

Write-LocalYaml `
    -Path (Join-Path $geminiRoot "config\ai-toolkit\local.yaml") `
    -Root $root

Write-LocalYaml `
    -Path (Join-Path $codexRoot "ai-toolkit\local.yaml") `
    -Root $root

Write-LocalYaml `
    -Path (Join-Path $claudeRoot "ai-toolkit\local.yaml") `
    -Root $root

Ensure-ManagedLink `
    -Path (Join-Path $geminiRoot "GEMINI.md") `
    -Target (Join-Path $root "antigravity\GEMINI.md") `
    -LinkType "SymbolicLink"

Ensure-ManagedLink `
    -Path (Join-Path $geminiRoot "config\skills") `
    -Target (Join-Path $root "shared\skills") `
    -LinkType "Junction"

Ensure-ManagedLink `
    -Path (Join-Path $codexRoot "AGENTS.md") `
    -Target (Join-Path $root "codex\instructions\AGENTS.md") `
    -LinkType "SymbolicLink"

Ensure-SkillLinks `
    -SkillsDir (Join-Path $codexRoot "skills") `
    -SourceDir (Join-Path $root "shared\skills")

Ensure-ManagedLink `
    -Path (Join-Path $claudeRoot "CLAUDE.md") `
    -Target (Join-Path $root "claude\instructions\CLAUDE.md") `
    -LinkType "SymbolicLink"

Ensure-SkillLinks `
    -SkillsDir (Join-Path $claudeRoot "skills") `
    -SourceDir (Join-Path $root "shared\skills")

Write-Step "Validation"

$checks = @(
    (Join-Path $geminiRoot "GEMINI.md"),
    (Join-Path $geminiRoot "config\skills"),
    (Join-Path $geminiRoot "config\ai-toolkit\local.yaml"),
    (Join-Path $codexRoot "AGENTS.md"),
    (Join-Path $codexRoot "skills"),
    (Join-Path $codexRoot "ai-toolkit\local.yaml"),
    (Join-Path $claudeRoot "CLAUDE.md"),
    (Join-Path $claudeRoot "skills"),
    (Join-Path $claudeRoot "ai-toolkit\local.yaml"),
    (Join-Path $root "config\defaults.yaml")
)

foreach ($check in $checks) {
    if (-not (Test-Path -LiteralPath $check)) {
        throw "Bootstrap validation failed: $check"
    }
    Write-Step "OK: $check"
}

$skillChecks = @(
    foreach ($skill in Get-ManagedSkills -SourceDir (Join-Path $root "shared\skills")) {
        Join-Path $geminiRoot "config\skills\$($skill.Name)"
        Join-Path $codexRoot "skills\$($skill.Name)"
        Join-Path $claudeRoot "skills\$($skill.Name)"
    }
)

foreach ($check in $skillChecks) {
    if (-not [System.IO.Directory]::Exists($check)) {
        throw "Bootstrap validation failed: $check"
    }
    Write-Step "OK: $check"
}

Write-Host ""
Write-Host "AI Toolkit bootstrap completed successfully."
Write-Host "Restart Antigravity, Codex and Claude Code if they were already open."
