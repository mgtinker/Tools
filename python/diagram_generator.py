#!/usr/bin/env python3
"""
Diagram generator for service architecture visualization.

Generates Mermaid diagrams for:
- Context diagrams (high-level service overview)
- Class diagrams (service structure and relationships)
- Flow diagrams (execution paths through services)
"""

from typing import Dict, List, Set, Tuple
from dataclasses import dataclass
from connectivity_analyzer import Service, ServiceConnection


@dataclass
class DiagramConfig:
    """Configuration for diagram generation."""
    include_external: bool = True  # Include external services
    max_depth: int = 3  # Max depth for flow diagrams
    group_by_repo: bool = True  # Group services by repository


class ContextDiagramGenerator:
    """Generates high-level context diagrams showing service interactions."""

    def __init__(self, services: Dict[str, Service], connections: List[ServiceConnection]):
        """Initialize with services and connections."""
        self.services = services
        self.connections = connections
        self.repos = self._group_by_repo()

    def _group_by_repo(self) -> Dict[str, List[str]]:
        """Group services by repository."""
        repos = {}
        for service_name, service in self.services.items():
            repo = service.repo_name
            if repo not in repos:
                repos[repo] = []
            repos[repo].append(service_name)
        return repos

    def generate(self) -> str:
        """Generate context diagram in Mermaid format."""
        lines = [
            "graph TB",
            "    classDef service fill:#4A90E2,stroke:#2E5C8A,color:#fff",
            "    classDef external fill:#50C878,stroke:#2D7A4A,color:#fff",
            "    classDef database fill:#F5A623,stroke:#8B6914,color:#fff",
            ""
        ]

        # Add nodes grouped by repository
        for repo, services in sorted(self.repos.items()):
            if len(services) > 1:
                lines.append(f"    subgraph {self._escape_name(repo)}")
                for service in sorted(services):
                    lines.append(f"        {self._escape_name(service)}[\"{service}\"]")
                lines.append("    end")
            else:
                for service in services:
                    lines.append(f"    {self._escape_name(service)}[\"{service}\"]")

        # Add connections
        lines.append("")
        added_edges = set()
        for conn in self.connections:
            edge_key = (conn.source_service, conn.target_service)
            if edge_key not in added_edges:
                source = self._escape_name(conn.source_service)
                target = self._escape_name(conn.target_service)
                label = conn.connection_type
                lines.append(f"    {source} -->|{label}| {target}")
                added_edges.add(edge_key)

        # Add style classes
        lines.append("")
        for service_name in self.services.keys():
            lines.append(f"    class {self._escape_name(service_name)} service")

        return "\n".join(lines)

    @staticmethod
    def _escape_name(name: str) -> str:
        """Escape service name for Mermaid."""
        return name.replace('-', '_').replace('.', '_')


class ClassDiagramGenerator:
    """Generates class/component diagrams showing service structure and properties."""

    def __init__(self, services: Dict[str, Service], connections: List[ServiceConnection]):
        """Initialize with services and connections."""
        self.services = services
        self.connections = connections

    def generate(self) -> str:
        """Generate class diagram in Mermaid format."""
        lines = [
            "classDiagram",
            "    class Service {",
            "        string name",
            "        string image",
            "        list ports",
            "        dict environment",
            "        list volumes",
            "        string language",
            "    }",
            ""
        ]

        # Group by repository
        repos = self._group_by_repo()

        # Add classes for each service
        for repo, services in sorted(repos.items()):
            for service_name in sorted(services):
                service = self.services[service_name]
                class_name = self._escape_name(service_name)

                lines.append(f"    class {class_name} {{")
                lines.append(f"        name: {service_name}")

                if service.image:
                    lines.append(f"        image: {service.image}")

                if service.language:
                    lines.append(f"        language: {service.language}")

                if service.ports:
                    ports_str = ','.join(service.ports[:3])  # Limit to 3
                    lines.append(f"        ports: {ports_str}")

                if service.volumes:
                    vol_count = len(service.volumes)
                    lines.append(f"        volumes: {vol_count} mounts")

                if service.environment:
                    env_count = len(service.environment)
                    lines.append(f"        env_vars: {env_count}")

                lines.append("    }")
                lines.append("")

        # Add relationships
        added_edges = set()
        for conn in self.connections:
            edge_key = (conn.source_service, conn.target_service)
            if edge_key not in added_edges:
                source = self._escape_name(conn.source_service)
                target = self._escape_name(conn.target_service)
                rel_type = "-->" if conn.connection_type == "dependency" else "--"
                lines.append(f"    {source} {rel_type} {target} : {conn.connection_type}")
                added_edges.add(edge_key)

        return "\n".join(lines)

    def _group_by_repo(self) -> Dict[str, List[str]]:
        """Group services by repository."""
        repos = {}
        for service_name, service in self.services.items():
            repo = service.repo_name
            if repo not in repos:
                repos[repo] = []
            repos[repo].append(service_name)
        return repos

    @staticmethod
    def _escape_name(name: str) -> str:
        """Escape service name for Mermaid."""
        return name.replace('-', '_').replace('.', '_')


class FlowDiagramGenerator:
    """Generates execution flow diagrams showing service call chains."""

    def __init__(self, services: Dict[str, Service], connections: List[ServiceConnection]):
        """Initialize with services and connections."""
        self.services = services
        self.connections = connections
        self.connection_map = self._build_connection_map()

    def _build_connection_map(self) -> Dict[str, List[str]]:
        """Build a map of service -> list of services it connects to."""
        conn_map = {}
        for service in self.services.keys():
            conn_map[service] = []

        for conn in self.connections:
            if conn.source_service in conn_map:
                if conn.target_service not in conn_map[conn.source_service]:
                    conn_map[conn.source_service].append(conn.target_service)

        return conn_map

    def generate(self, entry_point: str = None, max_depth: int = 3) -> str:
        """Generate flow diagram starting from entry point.
        
        Args:
            entry_point: Service to start from (default: first service alphabetically)
            max_depth: Maximum depth to traverse
            
        Returns:
            Mermaid flowchart diagram
        """
        if not self.services:
            return "graph TB\n    A[No services found]"

        # Use first service if no entry point specified
        if entry_point is None:
            entry_point = sorted(self.services.keys())[0]

        if entry_point not in self.services:
            return f"graph TB\n    A[Entry point '{entry_point}' not found]"

        lines = [
            "graph TD",
            "    classDef entry fill:#4A90E2,stroke:#2E5C8A,color:#fff",
            "    classDef process fill:#50C878,stroke:#2D7A4A,color:#fff",
            "    classDef endpoint fill:#F5A623,stroke:#8B6914,color:#fff",
            ""
        ]

        # Traverse the flow
        visited = set()
        nodes = []
        edges = []
        self._traverse_flow(entry_point, 0, max_depth, visited, nodes, edges)

        # Add nodes and edges
        lines.extend(nodes)
        lines.append("")
        lines.extend(edges)

        # Apply styles
        lines.append("")
        lines.append(f"    class {self._escape_name(entry_point)} entry")

        return "\n".join(lines)

    def _traverse_flow(self, service: str, depth: int, max_depth: int,
                       visited: Set[str], nodes: List[str], edges: List[str]):
        """Recursively traverse service call flow."""
        if depth > max_depth or service in visited:
            return

        visited.add(service)
        node_id = self._escape_name(service)
        node_label = f"{service} (Depth: {depth})"

        if depth == 0:
            nodes.append(f"    {node_id}[\"{service}\"]")
        elif service in self.services:
            nodes.append(f"    {node_id}[\"{service}\"]")
        else:
            nodes.append(f"    {node_id}[\"🔗 {service}\"]")

        # Add connections to next level
        for target in self.connection_map.get(service, []):
            target_id = self._escape_name(target)
            edges.append(f"    {node_id} --> {target_id}")

            # Recurse if not too deep
            if depth < max_depth:
                self._traverse_flow(target, depth + 1, max_depth, visited, nodes, edges)

    @staticmethod
    def _escape_name(name: str) -> str:
        """Escape service name for Mermaid."""
        return name.replace('-', '_').replace('.', '_')


class ExecutionFlowDiagramGenerator:
    """Generates detailed execution flow diagrams from entry to exit points."""

    def __init__(self, services: Dict[str, Service], connections: List[ServiceConnection]):
        """Initialize with services and connections."""
        self.services = services
        self.connections = connections
        self.connection_map = self._build_connection_map()

    def _build_connection_map(self) -> Dict[str, List[Tuple[str, str]]]:
        """Build a map of service -> list of (target, connection_type) tuples."""
        conn_map = {}
        for service in self.services.keys():
            conn_map[service] = []

        for conn in self.connections:
            if conn.source_service in conn_map:
                conn_map[conn.source_service].append((conn.target_service, conn.connection_type))

        return conn_map

    def generate_all_flows(self) -> str:
        """Generate execution flow diagrams for all identified flows."""
        lines = [
            "# Execution Flow Diagram",
            "",
            "Shows complete execution paths from entry points to exit points.",
            "",
        ]

        # Identify entry and exit points
        entry_points = self._find_entry_points()
        exit_points = self._find_exit_points()

        lines.append(f"## Entry Points: {', '.join(entry_points) if entry_points else 'None'}")
        lines.append(f"## Exit Points: {', '.join(exit_points) if exit_points else 'None'}")
        lines.append("")

        # Generate flow for each entry point
        for entry in sorted(entry_points):
            lines.append(f"### Flow Starting from {entry}")
            lines.append("")
            lines.append("```mermaid")
            flow_diagram = self.generate_flow(entry)
            lines.append(flow_diagram)
            lines.append("```")
            lines.append("")

        return "\n".join(lines)

    def generate_flow(self, entry_point: str, max_depth: int = 5) -> str:
        """Generate execution flow diagram from entry point to exit points."""
        if entry_point not in self.services:
            return f"graph TD\n    A[Entry point '{entry_point}' not found]"

        lines = [
            "graph TD",
            "    classDef entry fill:#4A90E2,stroke:#2E5C8A,color:#fff",
            "    classDef exit fill:#E74C3C,stroke:#8B1A1A,color:#fff",
            "    classDef http fill:#3498DB,stroke:#1E5A8E,color:#fff",
            "    classDef db fill:#F39C12,stroke:#7D4E0C,color:#fff",
            "    classDef msg fill:#9B59B6,stroke:#551F7E,color:#fff",
            "    classDef service fill:#50C878,stroke:#2D7A4A,color:#fff",
            ""
        ]

        visited = set()
        node_count = [0]  # Use list to maintain reference in nested function
        nodes = []
        edges = []

        # Traverse from entry point
        self._traverse_execution(entry_point, 0, max_depth, visited, nodes, edges, node_count)

        lines.extend(nodes)
        lines.append("")
        lines.extend(edges)

        # Apply classes
        lines.append("")
        lines.append(f"    class {self._escape_name(entry_point)} entry")

        # Mark exit points
        exit_points = self._find_exit_points()
        for exit_point in exit_points:
            lines.append(f"    class {self._escape_name(exit_point)} exit")

        return "\n".join(lines)

    def _traverse_execution(self, service: str, depth: int, max_depth: int,
                           visited: Set[str], nodes: List[str], edges: List[str],
                           node_count: List[int]):
        """Recursively traverse execution flow."""
        if depth > max_depth:
            return

        node_id = f"{self._escape_name(service)}_{depth}"

        # Avoid infinite recursion but allow revisits at different depths
        visited_key = (service, depth)
        if visited_key in visited:
            return
        visited.add(visited_key)

        # Add node
        nodes.append(f"    {node_id}[\"{service}\"]")

        # Add edges to connected services
        for target, conn_type in self.connection_map.get(service, []):
            target_id = f"{self._escape_name(target)}_{depth + 1}"
            label = conn_type.replace('_', ' ').title()
            edges.append(f"    {node_id} -->|{label}| {target_id}")

            # Recurse
            if depth < max_depth:
                self._traverse_execution(target, depth + 1, max_depth, visited, nodes, edges, node_count)

    def _find_entry_points(self) -> List[str]:
        """Find services that are not targets of any connection (entry points)."""
        targets = set()
        for conn in self.connections:
            targets.add(conn.target_service)

        entry_points = []
        for service in self.services.keys():
            if service not in targets:
                entry_points.append(service)

        # If all services have incoming connections, return all with no incoming external
        if not entry_points:
            # Return services that have fewer incoming connections
            incoming = {}
            for service in self.services.keys():
                incoming[service] = sum(1 for c in self.connections if c.target_service == service)
            if incoming:
                min_incoming = min(incoming.values())
                entry_points = [s for s, count in incoming.items() if count == min_incoming]

        return entry_points

    def _find_exit_points(self) -> List[str]:
        """Find services that have no outgoing connections (exit points)."""
        outgoing_services = set()
        for conn in self.connections:
            outgoing_services.add(conn.source_service)

        exit_points = []
        for service in self.services.keys():
            if service not in outgoing_services:
                exit_points.append(service)

        return exit_points

    @staticmethod
    def _escape_name(name: str) -> str:
        """Escape service name for Mermaid."""
        return name.replace('-', '_').replace('.', '_')
