import sqlite3
import os
from datetime import datetime
import re
import yaml

DATABASE_FILE = "vibe_coder.db"
PROTOCOLS_TABLE = "protocols"

class ProtocolManager:
    """Manages protocols, including database interaction and syncing."""

    def __init__(self, db_file: str = DATABASE_FILE):
        self.db_file = db_file
        self._initialize_db()

    def _initialize_db(self):
        """Initializes the SQLite database and creates the protocols table if it doesn't exist."""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {PROTOCOLS_TABLE} (
                    protocol_name TEXT PRIMARY KEY,
                    description TEXT,
                    content TEXT,
                    version TEXT,
                    last_synced DATETIME
                )
            """)
            conn.commit()
        print(f"Database initialized and '{PROTOCOLS_TABLE}' table ensured.")

    def sync_protocol(self, protocol_name: str, description: str, content: str, version: str):
        """Inserts or updates a protocol in the database."""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(f"""
                INSERT OR REPLACE INTO {PROTOCOLS_TABLE} 
                (protocol_name, description, content, version, last_synced)
                VALUES (?, ?, ?, ?, ?)
            """, (protocol_name, description, content, version, now))
            conn.commit()
        print(f"Protocol '{protocol_name}' synced to database.")

    def _resolve_includes(self, content: str, visited_protocols: set) -> str:
        """Recursively resolves {{include: protocol_name}} directives."""
        resolved_content = content
        include_pattern = re.compile(r'{{include: (.*?)}}')

        while True:
            match = include_pattern.search(resolved_content)
            if not match:
                break

            included_protocol_name = match.group(1).strip()

            if included_protocol_name in visited_protocols:
                print(f"Warning: Circular include detected for '{included_protocol_name}'. Skipping.")
                resolved_content = resolved_content.replace(match.group(0), f"[CIRCULAR INCLUDE: {included_protocol_name}]")
                continue

            # Temporarily add to visited to detect cycles in deeper recursion
            new_visited = visited_protocols.union({included_protocol_name})
            
            included_protocol_data = self.get_protocol(included_protocol_name, resolve_includes=False) # Fetch raw content
            
            if included_protocol_data:
                included_content = included_protocol_data["content"]
                # Recursively resolve includes within the included content
                resolved_included_content = self._resolve_includes(included_content, new_visited)
                resolved_content = resolved_content.replace(match.group(0), resolved_included_content, 1)
            else:
                print(f"Warning: Included protocol '{included_protocol_name}' not found. Replacing with placeholder.")
                resolved_content = resolved_content.replace(match.group(0), f"[PROTOCOL NOT FOUND: {included_protocol_name}]")
        
        return resolved_content

    def get_protocol(self, protocol_name: str, resolve_includes: bool = True) -> dict | None:
        """Retrieves a protocol from the database by name, optionally resolving includes."""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {PROTOCOLS_TABLE} WHERE protocol_name = ?", (protocol_name,))
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                protocol_data = dict(zip(columns, row))
                
                if resolve_includes:
                    protocol_data["content"] = self._resolve_includes(protocol_data["content"], {protocol_name})
                
                return protocol_data
            return None

    def list_protocols(self) -> list[dict]:
        """Lists all protocols in the database."""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT protocol_name, description, version, last_synced FROM {PROTOCOLS_TABLE}")
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]

    def _parse_markdown_protocol(self, file_path: str) -> tuple[dict, str] | None:
        """Parses a Markdown file for YAML frontmatter and content."""
        with open(file_path, 'r') as f:
            content = f.read()

        # Regex to find YAML frontmatter (--- ... ---)
        match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
        if match:
            yaml_str = match.group(1)
            markdown_content = content[match.end():].strip()
            try:
                metadata = yaml.safe_load(yaml_str)
                return metadata, markdown_content
            except yaml.YAMLError as e:
                print(f"Error parsing YAML in {file_path}: {e}")
                return None
        return {}, content # No frontmatter, return empty metadata and full content

    def sync_from_markdown_directory(self, md_dir: str = "protocols_md"):
        """Scans a directory for Markdown protocols and syncs them to the database."""
        print(f"Scanning '{md_dir}' for Markdown protocols...")
        for filename in os.listdir(md_dir):
            if filename.endswith(".md"):
                file_path = os.path.join(md_dir, filename)
                parsed_data = self._parse_markdown_protocol(file_path)
                if parsed_data:
                    metadata, content = parsed_data
                    protocol_name = metadata.get("protocol_name")
                    description = metadata.get("description", "")
                    version = metadata.get("version", "1.0")

                    if protocol_name:
                        self.sync_protocol(protocol_name, description, content, version)
                    else:
                        print(f"Warning: Skipping {filename} - 'protocol_name' missing in frontmatter.")
                else:
                    print(f"Warning: Skipping {filename} - could not parse.")
        print(f"Finished syncing from '{md_dir}'.")

if __name__ == "__main__":
    manager = ProtocolManager()
    
    # Clear existing test protocol from previous run if any
    with sqlite3.connect(DATABASE_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {PROTOCOLS_TABLE} WHERE protocol_name = 'test_protocol'")
        cursor.execute(f"DELETE FROM {PROTOCOLS_TABLE} WHERE protocol_name = 'example_protocol'")
        cursor.execute(f"DELETE FROM {PROTOCOLS_TABLE} WHERE protocol_name = 'another_protocol'")
        conn.commit()

    # Create a dummy protocol for inclusion
    manager.sync_protocol(
        "another_protocol", 
        "A protocol to be included", 
        "## Included Content\nThis content comes from 'another_protocol'.", 
        "0.1"
    )

    # Sync from Markdown directory (this will add example_protocol)
    manager.sync_from_markdown_directory()

    # Retrieve and print the example protocol with includes resolved
    protocol = manager.get_protocol("example_protocol")
    print("\nRetrieved Example Protocol (with includes resolved):")
    print(protocol)

    # List all protocols
    print("\nAll Protocols:")
    for p in manager.list_protocols():
        print(p)
