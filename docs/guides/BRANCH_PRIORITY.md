# Branch Priority Guide

Learn how to use the branch priority feature to control which branches the GitLab Service Analyzer clones for analysis.

## Overview

The **branch priority** feature allows you to specify multiple branches that the analyzer will try to clone, in order of preference. This is useful when:

- You want to analyze production configurations only
- You need stable/release branches for architecture documentation
- Different repositories use different branch naming conventions (main vs master)
- You want to compare architectures across different deployment stages

## How It Works

When branch priority is configured, the analyzer:

1. Attempts to clone using the first branch in the priority list
2. If that branch doesn't exist, tries the next branch
3. Continues until a branch is found
4. If none of the specified branches exist, falls back to the repository's default branch

## Configuration

Add `branch_priority` to your `config.yaml` under the `gitlab` section:

```yaml
gitlab:
  url: 'https://gitlab.example.com'
  token: 'glpat-your-token'
  group_id: null
  branch_priority: ['production', 'staging', 'main', 'develop']
```

### Branch Priority Options

- **Empty list** `[]` - Always use the repository's default branch (default behavior)
- **Single branch** `['main']` - Try main, fall back to default
- **Multiple branches** `['production', 'staging', 'main']` - Try in order

## Example Configurations

### Production Architecture Analysis

Analyze production configurations for all services:

```yaml
gitlab:
  url: 'https://gitlab.example.com'
  token: 'glpat-your-token'
  branch_priority: ['production', 'main']
```

**Behavior:** 
- Clones production branch if available
- Falls back to main if production doesn't exist
- Uses default branch if neither exists

### Normalize Branch Naming

Handle repositories with different branch naming conventions:

```yaml
gitlab:
  url: 'https://gitlab.example.com'
  token: 'glpat-your-token'
  branch_priority: ['main', 'master', 'develop']
```

**Behavior:**
- Tries main (GitHub convention)
- Then tries master (older Git convention)
- Then tries develop (alternative naming)
- Falls back to whatever the repo default is

### Multi-Stage Analysis

Compare architectures across deployment stages:

```yaml
gitlab:
  url: 'https://gitlab.example.com'
  token: 'glpat-your-token'
  branch_priority: ['stable', 'release', 'main', 'develop']
```

**Behavior:**
- Prefers stable branch (released versions)
- Then release (upcoming releases)
- Then main (current development)
- Then develop (experimental code)

### Default Branch (No Priority)

Use all repositories' default branches:

```yaml
gitlab:
  url: 'https://gitlab.example.com'
  token: 'glpat-your-token'
  branch_priority: []  # or omit this line entirely
```

## Command Line Usage

The branch priority is set via configuration file. There's no command-line override for branches, but you can:

1. Create multiple config files with different priorities:
   ```bash
   python3 gitlab_service_analyzer.py --config production.yaml
   python3 gitlab_service_analyzer.py --config staging.yaml
   python3 gitlab_service_analyzer.py --config development.yaml
   ```

2. Edit your config and re-run:
   ```bash
   # Edit config.yaml to change branch_priority
   nano config.yaml
   python3 gitlab_service_analyzer.py --config config.yaml
   ```

## Output Indication

When the analyzer clones a repository, the output shows which branch was used:

```
  Cloning microservice-api... ✓ (branch: production)
  Cloning user-service... ✓ (branch: main)
  Cloning auth-service... ✓ (default branch)
```

This shows:
- `microservice-api` used the `production` branch (first in priority)
- `user-service` used the `main` branch (second in priority)
- `auth-service` none of the priority branches existed, so default was used

## Use Cases

### Case 1: Shipping Documentation

Document your production system accurately:

```yaml
branch_priority: ['release', 'production', 'main']
```

This ensures the generated architecture documentation matches what's actually running in production.

### Case 2: Legacy Systems

Handle repositories with inconsistent naming:

```yaml
branch_priority: ['main', 'master', 'trunk']
```

Covers modern (main), traditional (master), and older (trunk) naming conventions.

### Case 3: Feature Branch Analysis

Compare a development feature against production:

Create two configs:
```yaml
# production.yaml
branch_priority: ['production', 'main']

# feature.yaml  
branch_priority: ['feature/new-service', 'main']
```

Then compare outputs:
```bash
python3 gitlab_service_analyzer.py --config production.yaml --output production.md
python3 gitlab_service_analyzer.py --config feature.yaml --output feature.md
# Diff to see what changes in architecture
```

## Tips and Best Practices

1. **Keep lists short** - Prioritize the most common 2-3 branches
   - Longer lists may slow down analysis slightly (tries non-existent branches)
   - Recommended: 1-4 branches max

2. **Order matters** - Most specific/preferred branches first
   - `['production', 'main']` - prefers production
   - `['main', 'production']` - prefers main

3. **Know your naming conventions** - Use what your team actually uses
   - If 90% of repos use `main`, put it first
   - If 50/50 split, use `['main', 'master']`

4. **Test with small groups first** - Before analyzing all projects
   ```yaml
   gitlab:
     group_id: 123  # Specific group
     branch_priority: ['production', 'main']
   ```

5. **Document your choices** - Comment in config for future reference
   ```yaml
   # Branch priority: Try production first (deployed state), 
   # fall back to main (development), then repo default
   branch_priority: ['production', 'main']
   ```

## Troubleshooting

### "Failed to clone" errors with branch priority

This can happen if:
- Branch names are case-sensitive (use correct case)
- Branch doesn't exist in any repository (all use default fallback)
- Network/auth issues (but would happen without branch priority too)

**Solution:** Check branch names in GitLab UI and update config.

### Expected branch not being used

Branches are tried in exact order. If a branch exists early, later branches won't be tried.

**Example:**
```yaml
branch_priority: ['develop', 'main']
# If 'develop' exists, 'main' is never used
```

**Solution:** Reorder to match your preferences.

### Performance with many branches

Each branch clone attempt has a small network overhead. With 5 branches and 100 repos, you might wait longer.

**Solution:** Limit to 2-3 most common branches.

## See Also

- [Configuration Reference](../references/CONFIGURATION.md) - Full config options
- [Service Analyzer How-To](./SERVICE_ANALYZER_HOWTO.md) - General analyzer guide
- [Getting Started](./GETTING_STARTED.md) - Setup instructions
