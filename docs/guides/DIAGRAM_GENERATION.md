# Diagram Generation Guide

Learn how to use automatic diagram generation to visualize your service architecture.

## Overview

The GitLab Service Analyzer automatically generates three types of Mermaid diagrams to help you understand your microservice architecture:

1. **Context Diagram** - High-level overview of service interactions
2. **Service Structure Diagram** - Components and their properties  
3. **Execution Flow Diagram** - Service call chains from entry to exit points

All diagrams are rendered directly in the markdown documentation and in GitHub pull requests.

## Diagram Types

### Context Diagram

**Purpose:** High-level overview of all services and their connections.

**Shows:**
- All services grouped by repository
- Connection types between services
- Overall system architecture

**Use Case:** Get a quick understanding of which services talk to each other.

**Example:**
```mermaid
graph TB
    subgraph API
        api-gateway["api-gateway"]
        auth-service["auth-service"]
    end
    subgraph Data
        user-db["user-db"]
    end
    api-gateway -->|http| auth-service
    auth-service -->|database| user-db
```

### Service Structure Diagram

**Purpose:** Show the structure, properties, and relationships of services.

**Shows:**
- Service name, image, language
- Ports, volumes, and environment variables
- Relationships between services
- Connection types

**Use Case:** Document detailed service configuration and properties.

**Example:**
```mermaid
classDiagram
    class api_gateway {
        name: api-gateway
        image: nginx:latest
        ports: 80,443
        env_vars: 5
    }
    class auth_service {
        name: auth-service
        image: auth:1.0
        language: Python
        env_vars: 3
    }
    api_gateway --> auth_service : http
```

### Execution Flow Diagram

**Purpose:** Show how requests flow through your services.

**Shows:**
- Entry points (services with no incoming connections)
- Exit points (services with no outgoing connections)
- Complete call chains
- Connection types between each hop

**Use Case:** Understand request paths and service dependencies.

**Example:**
```mermaid
graph TD
    api["API Gateway"]
    auth["Auth Service"]
    db["User Database"]
    cache["Redis Cache"]
    
    api -->|authenticate| auth
    auth -->|query| db
    auth -->|store session| cache
    db --> result["User Data Returned"]
```

## Configuration

Enable or customize diagram generation in `config.yaml`:

```yaml
diagrams:
  # Enable automatic diagram generation
  enabled: true
  
  # Include specific diagram types
  include_context: true      # Context diagram
  include_class: true        # Service structure diagram
  include_flow: true         # Execution flow diagram
  
  # Maximum depth for flow diagram traversal
  flow_max_depth: 3
  
  # Group services by repository in diagrams
  group_by_repo: true
```

### Configuration Options

#### `enabled`
- **Type:** Boolean
- **Default:** `true`
- **Effect:** Enables/disables all diagram generation

#### `include_context`
- **Type:** Boolean
- **Default:** `true`
- **Effect:** Includes/excludes context diagram from output

#### `include_class`
- **Type:** Boolean
- **Default:** `true`
- **Effect:** Includes/excludes service structure diagram

#### `include_flow`
- **Type:** Boolean
- **Default:** `true`
- **Effect:** Includes/excludes execution flow diagram

#### `flow_max_depth`
- **Type:** Integer
- **Default:** `3`
- **Range:** 1-10 (higher = more detail, slower traversal)
- **Effect:** How many levels deep to traverse service call chains

#### `group_by_repo`
- **Type:** Boolean
- **Default:** `true`
- **Effect:** Groups services by repository in context diagram

## Usage Examples

### Basic Setup

1. **Enable all diagrams (default):**
   ```yaml
   diagrams:
     enabled: true
   ```

2. **Run analysis:**
   ```bash
   python3 gitlab_service_analyzer.py --config config.yaml
   ```

3. **View diagrams in generated markdown:**
   ```bash
   cat architecture.md
   ```

### Customized Setup

**Deep flow analysis:**
```yaml
diagrams:
  enabled: true
  flow_max_depth: 5  # Traverse deeper call chains
  include_context: true
  include_class: true
  include_flow: true
```

**Minimal diagrams (faster generation):**
```yaml
diagrams:
  enabled: true
  include_context: true   # Only high-level overview
  include_class: false
  include_flow: false
```

**Disable diagrams (faster analysis):**
```yaml
diagrams:
  enabled: false  # Only generate text documentation
```

## Understanding Flow Diagrams

### Entry and Exit Points

Flow diagrams automatically identify:

**Entry Points:** Services with no incoming connections
- Usually API gateways, load balancers, or external clients
- Requests start here

**Exit Points:** Services with no outgoing connections  
- Usually databases, caches, external APIs, or response services
- Requests end here

### Flow Traversal

The diagram traverses from entry points following all connections:

```
Client Request
     ↓
Entry Point (API Gateway)
     ↓
Business Logic Service
     ↓
Data Service
     ↓
Exit Point (Database)
```

Each hop shows the connection type (HTTP, database query, etc.)

### Multiple Flows

If multiple entry points exist, the analyzer generates flow diagrams for the primary entry point, with alternatives listed separately.

## Examples in Documentation

### Production Architecture

```yaml
diagrams:
  enabled: true
  group_by_repo: true
  flow_max_depth: 4  # Show complete request paths
```

Generated diagrams show:
- All services grouped by team/repo
- Complete request flow from API to database
- All intermediate services

### Development/Testing

```yaml
diagrams:
  enabled: true
  include_flow: true
  flow_max_depth: 2  # Quick overview
```

Generated diagrams show:
- Quick service overview
- Key paths only
- Faster documentation generation

## Diagram Limitations

**Current Limitations:**
- One entry point per flow diagram (primary is shown)
- Maximum depth prevents infinite loops
- Simplified representation (not 1:1 to actual traffic)
- Mermaid syntax limitations for large architectures

**Best Practices:**
- Keep service count under 50 per diagram for clarity
- Use `flow_max_depth: 3-4` for most scenarios
- For large systems, consider analyzing subgroups

## Rendering

### In GitHub Markdown

Diagrams render automatically in:
- GitHub README.md files
- GitHub pull requests
- GitHub issues
- GitHub discussions

### Locally

View diagrams using:
- VS Code with Markdown preview (Mermaid extension)
- GitHub web interface
- Online Mermaid editor: https://mermaid.live

### In Documentation

Diagrams are embedded as Mermaid code blocks:

```markdown
## Architecture Diagrams

### Context Diagram
```mermaid
<diagram content here>
```
```

## Tips and Best Practices

1. **Review diagrams early** - Use diagrams to validate architecture understanding
2. **Share with team** - Diagrams are great for onboarding and discussions
3. **Keep them updated** - Re-run analyzer when architecture changes
4. **Adjust depth** - Increase `flow_max_depth` for complex systems
5. **Use branch priority** - Analyze specific branches for different environments

## Troubleshooting

### Diagram Not Rendering

**Problem:** Diagram shows as code block instead of visual

**Solution:** 
- Check Markdown viewer supports Mermaid (GitHub does)
- Try online Mermaid editor: https://mermaid.live
- Copy code block and paste in Mermaid editor

### Diagram Too Complex

**Problem:** Diagram is cluttered and hard to read

**Solutions:**
1. Reduce `flow_max_depth` to show fewer levels
2. Use `group_by_repo: true` to organize services
3. Analyze specific group_id instead of all projects
4. Focus on specific service interactions

### Missing Connections

**Problem:** Some connections aren't shown in diagram

**Reasons:**
1. Max depth reached - increase `flow_max_depth`
2. Connection type not detected - check code patterns
3. Services in different groups - analyzer needs access to all repos

## Diagram Styling

Diagrams use color coding:

**Context Diagram:**
- Blue - Service nodes
- Green - External services
- Orange - Databases

**Flow Diagram:**
- Blue - Entry points (API Gateway, etc.)
- Red - Exit points (Databases, etc.)
- Green - Processing services

**Class Diagram:**
- Shows service details as class properties

## Integration with CI/CD

### Generate Architecture Docs in Pipeline

```yaml
# Example GitHub Action
- name: Generate Architecture Diagrams
  run: |
    cd python
    python3 gitlab_service_analyzer.py --config config.yaml
    
- name: Commit Updated Docs
  run: |
    git add architecture.md
    git commit -m "Update architecture diagrams"
    git push
```

## See Also

- [Configuration Reference](../references/CONFIGURATION.md) - Full config options
- [Service Analyzer How-To](./SERVICE_ANALYZER_HOWTO.md) - General usage guide
- [Branch Priority Guide](./BRANCH_PRIORITY.md) - Branch selection
- [Mermaid Documentation](https://mermaid.js.org/) - Diagram syntax reference
