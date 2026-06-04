param(
    [Parameter(Mandatory=$true)]
    [string]$Name
)

# Usage: .\create_feature_branch.ps1 -Name my-feature
$branch = "feature/$Name"
Write-Host "Creating feature branch $branch from develop..."
if (-not (git rev-parse --verify develop 2>$null)) {
    git fetch origin develop:develop || Write-Host "No remote develop found; creating local develop from main.";
}

git checkout develop
git pull --ff-only || Write-Host "Could not fast-forward develop; please resolve manually."

git checkout -b $branch
Write-Host "Branch created locally: $branch"
Write-Host "To push: git push -u origin $branch"
