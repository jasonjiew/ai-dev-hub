# Requires Git and PowerShell 5.1+. Read-only; emits JSON to stdout.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$RepoPath,
    [string]$BaseRef,
    [ValidateSet('MergeBase', 'Endpoints')]
    [string]$Comparison = 'MergeBase'
)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path -LiteralPath $RepoPath).ProviderPath
if (-not (Test-Path -LiteralPath $repoRoot -PathType Container)) {
    throw 'RepoPath must be a directory.'
}
$gitExecutable = Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $gitExecutable) {
    throw 'Git is not available.'
}
$previousLocks = $env:GIT_OPTIONAL_LOCKS
$previousPrompt = $env:GIT_TERMINAL_PROMPT
$gitDiagnostics = New-Object 'System.Collections.Generic.List[string]'

function ConvertTo-WindowsArgument {
    param([string]$Value)
    # Windows native argv quoting; no shell evaluates this text (PowerShell 5.1 fallback).
    $escaped = [regex]::Replace($Value, '(\\*)"', '$1$1\"')
    $escaped = [regex]::Replace($escaped, '(\\+)$', '$1$1')
    return '"' + $escaped + '"'
}

function Invoke-GitReadOnly {
    param([string[]]$GitArguments)
    $arguments = @('--no-pager', '-c', 'core.fsmonitor=false', '-c', 'color.ui=false', '-C', $repoRoot) + $GitArguments
    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $gitExecutable.Source
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.StandardOutputEncoding = [Text.Encoding]::UTF8
    $startInfo.StandardErrorEncoding = [Text.Encoding]::UTF8
    if ($null -ne $startInfo.PSObject.Properties['ArgumentList']) {
        foreach ($argument in $arguments) { $startInfo.ArgumentList.Add($argument) }
    }
    else {
        $startInfo.Arguments = ($arguments | ForEach-Object { ConvertTo-WindowsArgument $_ }) -join ' '
    }
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    try {
        [void]$process.Start()
        $stdoutTask = $process.StandardOutput.ReadToEndAsync()
        $stderrTask = $process.StandardError.ReadToEndAsync()
        $process.WaitForExit()
        $stdout = $stdoutTask.GetAwaiter().GetResult()
        $stderr = $stderrTask.GetAwaiter().GetResult()
        if ($process.ExitCode -ne 0) {
            throw ('Git query failed (exit ' + $process.ExitCode + '): ' + $stderr.Trim())
        }
        if (-not [string]::IsNullOrWhiteSpace($stderr)) { $gitDiagnostics.Add($stderr.Trim()) }
        return @($stdout -split '\r?\n' | Where-Object { $_ -ne '' })
    }
    finally { $process.Dispose() }
}

try {
    $env:GIT_OPTIONAL_LOCKS = '0'
    $env:GIT_TERMINAL_PROMPT = '0'
    $reportedRoot = (Invoke-GitReadOnly @('rev-parse', '--show-toplevel') | Select-Object -First 1)
    if ([IO.Path]::GetFullPath($reportedRoot).TrimEnd('\', '/') -ne [IO.Path]::GetFullPath($repoRoot).TrimEnd('\', '/')) {
        throw 'RepoPath must be the explicit Git root; a nested directory is not accepted.'
    }
    $headSha = (Invoke-GitReadOnly @('rev-parse', '--verify', 'HEAD') | Select-Object -First 1)
    $branch = (Invoke-GitReadOnly @('rev-parse', '--abbrev-ref', 'HEAD') | Select-Object -First 1)
    $baseSha = $null
    $diffBase = $null
    $committedDiff = @()
    if ($PSBoundParameters.ContainsKey('Comparison') -and -not $PSBoundParameters.ContainsKey('BaseRef')) {
        throw 'Specify BaseRef when selecting a comparison.'
    }
    if ($PSBoundParameters.ContainsKey('BaseRef')) {
        if ([string]::IsNullOrWhiteSpace($BaseRef) -or $BaseRef.StartsWith('-')) {
            throw 'BaseRef must be a non-empty local commit or ref, not an option.'
        }
        $baseSha = (Invoke-GitReadOnly @('rev-parse', '--verify', '--end-of-options', ($BaseRef + '^{commit}')) | Select-Object -First 1)
        $diffBase = $baseSha
        if ($Comparison -eq 'MergeBase') {
            $bases = @(Invoke-GitReadOnly @('merge-base', '--all', $baseSha, $headSha))
            if ($bases.Count -ne 1) { throw 'MR comparison requires a unique merge base.' }
            $diffBase = $bases[0]
        }
        $committedDiff = @(Invoke-GitReadOnly @('diff', '--no-ext-diff', '--no-textconv', '--name-status', $diffBase, $headSha, '--'))
    }
    [ordered]@{
        schemaVersion = 2
        repository = $reportedRoot
        gitVersion = (Invoke-GitReadOnly @('--version') | Select-Object -First 1)
        head = $headSha
        branch = $branch
        detachedHead = ($branch -eq 'HEAD')
        baseRef = $BaseRef
        base = $baseSha
        comparison = if ($baseSha) { $Comparison } else { 'Local' }
        diffBase = $diffBase
        committedBaseToHead = $committedDiff
        statusPorcelainV1 = @(Invoke-GitReadOnly @('status', '--porcelain=v1', '--untracked-files=all'))
        staged = @(Invoke-GitReadOnly @('diff', '--no-ext-diff', '--no-textconv', '--cached', '--name-status', '--'))
        unstaged = @(Invoke-GitReadOnly @('diff', '--no-ext-diff', '--no-textconv', '--name-status', '--'))
        diagnostics = @($gitDiagnostics.ToArray())
        verification = 'not-run; Git metadata is not test or build evidence'
    } | ConvertTo-Json -Depth 5
}
finally {
    $env:GIT_OPTIONAL_LOCKS = $previousLocks
    $env:GIT_TERMINAL_PROMPT = $previousPrompt
}
