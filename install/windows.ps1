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
        "antigravity\skills",
        "codex\instructions\AGENTS.md",
        "codex\skills"
    )

    foreach ($relative in $required) {
        $path = Join-Path $Root $relative
        if (-not (Test-Path -LiteralPath $path)) {
            throw "Required toolkit resource not found: $path"
        }
    }
}

function Backup-ExistingPath {
    param([string]$Path)

    $timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backup = "$Path.ai-toolkit-backup-$timestamp"
    Move-Item -LiteralPath $Path -Destination $backup
    Write-Step "Existing path moved to: $backup"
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

    if (Test-Path -LiteralPath $Path) {
        $existing = Get-Item -LiteralPath $Path -Force
        $existingTarget = $null

        if ($existing.PSObject.Properties.Name -contains "Target") {
            $existingTarget = [string]$existing.Target
        }

        if ($existingTarget) {
            try {
                $resolvedExisting = (Resolve-Path -LiteralPath $Path).Path
                $resolvedTarget = (Resolve-Path -LiteralPath $Target).Path

                if ($resolvedExisting -eq $resolvedTarget) {
                    Write-Step "Link already configured: $Path"
                    return
                }
            } catch {
                # Broken or incompatible link; handled below.
            }
        }

        if (-not $Force) {
            throw "Path already exists and is not the expected managed link: $Path. Re-run with -Force to back it up and replace it."
        }

        Backup-ExistingPath -Path $Path
    }

    New-Item -ItemType $LinkType -Path $Path -Target $Target | Out-Null
    Write-Step "Created $LinkType: $Path -> $Target"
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

    Set-Content -LiteralPath $Path -Value $content -Encoding utf8NoBOM
    Write-Step "Wrote bootstrap: $Path"
}

$root = Resolve-ToolkitRoot -ExplicitRoot $ToolkitRoot
Assert-Toolkit -Root $root

Write-Step "Toolkit root: $root"

$geminiRoot = Join-Path $HOME ".gemini"
$codexRoot = Join-Path $HOME ".codex"

Write-LocalYaml `
    -Path (Join-Path $geminiRoot "config\ai-toolkit\local.yaml") `
    -Root $root

Write-LocalYaml `
    -Path (Join-Path $codexRoot "ai-toolkit\local.yaml") `
    -Root $root

Ensure-ManagedLink `
    -Path (Join-Path $geminiRoot "GEMINI.md") `
    -Target (Join-Path $root "antigravity\GEMINI.md") `
    -LinkType "SymbolicLink"

Ensure-ManagedLink `
    -Path (Join-Path $geminiRoot "config\skills") `
    -Target (Join-Path $root "antigravity\skills") `
    -LinkType "Junction"

Ensure-ManagedLink `
    -Path (Join-Path $codexRoot "AGENTS.md") `
    -Target (Join-Path $root "codex\instructions\AGENTS.md") `
    -LinkType "SymbolicLink"

Ensure-ManagedLink `
    -Path (Join-Path $codexRoot "skills") `
    -Target (Join-Path $root "codex\skills") `
    -LinkType "Junction"

Write-Step "Validation"

$checks = @(
    (Join-Path $geminiRoot "GEMINI.md"),
    (Join-Path $geminiRoot "config\skills"),
    (Join-Path $geminiRoot "config\ai-toolkit\local.yaml"),
    (Join-Path $codexRoot "AGENTS.md"),
    (Join-Path $codexRoot "skills"),
    (Join-Path $codexRoot "ai-toolkit\local.yaml"),
    (Join-Path $root "config\defaults.yaml")
)

foreach ($check in $checks) {
    if (-not (Test-Path -LiteralPath $check)) {
        throw "Bootstrap validation failed: $check"
    }
    Write-Step "OK: $check"
}

Write-Host ""
Write-Host "AI Toolkit bootstrap completed successfully."
Write-Host "Restart Antigravity and Codex if they were already open."
