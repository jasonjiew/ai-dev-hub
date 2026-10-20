#requires -Version 7.2
[CmdletBinding(SupportsShouldProcess)]
param(
    [string] $WorkspaceRoot = (Split-Path -Parent $PSScriptRoot)
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$env:GIT_OPTIONAL_LOCKS = '0'
$taskRoot = (Resolve-Path -LiteralPath $WorkspaceRoot).ProviderPath.TrimEnd('\', '/')
$taskSource = Join-Path $taskRoot '.agents/skills'
$taskTarget = Join-Path $taskRoot '.claude/skills'
$taskWork = Join-Path $taskRoot '_work'

function Assert-WorkspacePath([string] $Path) {
    $taskAbsolute = [IO.Path]::GetFullPath($Path)
    $taskPrefix = $taskRoot + [IO.Path]::DirectorySeparatorChar
    if (-not $taskAbsolute.StartsWith($taskPrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Path is outside the workspace: $taskAbsolute"
    }
    # A linked parent could redirect a move or backup outside the selected workspace.
    $taskParent = Split-Path -Parent $taskAbsolute
    while ($taskParent -ne $taskRoot) {
        if (Test-Path -LiteralPath $taskParent) {
            $taskItem = Get-Item -LiteralPath $taskParent -Force
            if ($taskItem.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw "Linked parent must be inspected before migration: $taskParent"
            }
        }
        $taskParent = Split-Path -Parent $taskParent
    }
}

function Get-SkillManifest([string] $Directory) {
    $taskManifest = @{}
    foreach ($taskItem in Get-ChildItem -LiteralPath $Directory -Recurse -Force) {
        if ($taskItem.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Nested link must be inspected before migration: $($taskItem.FullName)"
        }
        if (-not $taskItem.PSIsContainer) {
            $taskRelative = [IO.Path]::GetRelativePath($Directory, $taskItem.FullName)
            $taskManifest[$taskRelative] = (Get-FileHash -LiteralPath $taskItem.FullName -Algorithm SHA256).Hash
        }
    }
    return ,$taskManifest
}

Assert-WorkspacePath $taskSource
Assert-WorkspacePath $taskTarget
Assert-WorkspacePath $taskWork
if ((Get-Item -LiteralPath $taskSource -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
    throw 'The authoritative skills directory must be a regular directory.'
}
$taskGitRoot = & git -C $taskRoot rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0 -or [IO.Path]::GetFullPath($taskGitRoot).TrimEnd('\', '/') -ne $taskRoot) {
    throw 'WorkspaceRoot must be the Git repository root.'
}
$taskSkills = @(Get-ChildItem -LiteralPath $taskSource -Directory -Force)
if ($taskSkills.Count -eq 0) { throw 'No authoritative skills found.' }
foreach ($taskSkill in $taskSkills) {
    if (-not (Test-Path -LiteralPath (Join-Path $taskSkill.FullName 'SKILL.md') -PathType Leaf)) {
        throw "Missing SKILL.md: $($taskSkill.FullName)"
    }
}
$taskAllLinked = Test-Path -LiteralPath $taskTarget
if ($taskAllLinked) {
    if ((Get-Item -LiteralPath $taskTarget -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'The Claude skills container is already a link; inspect it before changing the layout.'
    }
    foreach ($taskEntry in Get-ChildItem -LiteralPath $taskTarget -Force) {
        $taskExpected = Join-Path $taskSource $taskEntry.Name
        if ($taskEntry.Name -notin $taskSkills.Name) { throw "Unexpected Claude entry: $($taskEntry.FullName)" }
        if ($taskEntry.LinkType -eq 'SymbolicLink') {
            if ($taskEntry.ResolveLinkTarget($true).FullName -ne $taskExpected) {
                throw "Claude link points elsewhere: $($taskEntry.FullName)"
            }
        } elseif ($taskEntry.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Unsupported link type: $($taskEntry.FullName)"
        } elseif ($taskEntry.PSIsContainer) {
            $taskAllLinked = $false
            $taskLeft = Get-SkillManifest $taskExpected
            $taskRight = Get-SkillManifest $taskEntry.FullName
            if ($taskLeft.Count -ne $taskRight.Count) { throw "Skill copies differ: $($taskEntry.Name)" }
            foreach ($taskKey in $taskLeft.Keys) {
                if ($taskRight[$taskKey] -ne $taskLeft[$taskKey]) { throw "Skill copies differ: $($taskEntry.Name)/$taskKey" }
            }
        } elseif ([IO.File]::ReadAllText($taskEntry.FullName) -ceq "../../.agents/skills/$($taskEntry.Name)") {
            # Git with core.symlinks=false can check out a link as a small text file.
            $taskAllLinked = $false
        } else {
            throw "Unexpected Claude file: $($taskEntry.FullName)"
        }
    }
    if (@(Get-ChildItem -LiteralPath $taskTarget -Force).Count -ne $taskSkills.Count) { $taskAllLinked = $false }
}
if (-not $PSCmdlet.ShouldProcess($taskTarget, 'Replace identical copies with relative symbolic links and set repository-local core.symlinks=true')) { return }

$taskBackup = $null
$taskCreated = @()
if (-not $taskAllLinked) {
    # Check privileges before moving any existing entry. Windows may require elevation or Developer Mode.
    New-Item -ItemType Directory -Path $taskWork -Force | Out-Null
    $taskProbe = Join-Path $taskWork ('skill-link-probe-' + [guid]::NewGuid().ToString('N'))
    $taskProbeTarget = [string]::Join([IO.Path]::DirectorySeparatorChar, @('..', '.agents', 'skills'))
    [IO.Directory]::CreateSymbolicLink($taskProbe, $taskProbeTarget) | Out-Null
    Remove-Item -LiteralPath $taskProbe -Force
    if (Test-Path -LiteralPath $taskTarget) {
        $taskBackup = Join-Path $taskWork ('claude-skills-before-links-' + [guid]::NewGuid().ToString('N'))
        Assert-WorkspacePath $taskBackup
        Move-Item -LiteralPath $taskTarget -Destination $taskBackup
    }
    try {
        New-Item -ItemType Directory -Path $taskTarget -Force | Out-Null
        foreach ($taskSkill in $taskSkills) {
            $taskLink = Join-Path $taskTarget $taskSkill.Name
            $taskRelativeTarget = [string]::Join([IO.Path]::DirectorySeparatorChar, @('..', '..', '.agents', 'skills', $taskSkill.Name))
            [IO.Directory]::CreateSymbolicLink($taskLink, $taskRelativeTarget) | Out-Null
            $taskCreated += $taskLink
            if ((Get-Item -LiteralPath $taskLink -Force).ResolveLinkTarget($true).FullName -ne $taskSkill.FullName) {
                throw "Created link points elsewhere: $taskLink"
            }
            if ((Get-FileHash -LiteralPath (Join-Path $taskLink 'SKILL.md')).Hash -ne (Get-FileHash -LiteralPath (Join-Path $taskSkill.FullName 'SKILL.md')).Hash) {
                throw "Created link cannot read the authoritative skill: $taskLink"
            }
        }
    } catch {
        foreach ($taskLink in $taskCreated) { Remove-Item -LiteralPath $taskLink -Force }
        if (Test-Path -LiteralPath $taskTarget) { [IO.Directory]::Delete($taskTarget) }
        if ($null -ne $taskBackup) { Move-Item -LiteralPath $taskBackup -Destination $taskTarget }
        throw
    }
}
& git -C $taskRoot config --local core.symlinks true
if ($LASTEXITCODE -ne 0) { throw 'Links are in place, but repository-local Git configuration could not be updated.' }
Write-Output "Ready: $($taskSkills.Count) relative skill links; repository-local core.symlinks=true."
if ($null -ne $taskBackup) { Write-Output "Previous copies preserved at: $taskBackup" }
