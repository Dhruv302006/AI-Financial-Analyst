import re
import os
from typing import List, Dict, Any

class Chunker:
    def __init__(self):
        # Regex to find rule IDs like EXP-001, TRV-101, etc.
        self.rule_id_pattern = re.compile(r'\b[A-Z]{3}-\d{3}\b')
        # Regex to find effective dates like January 1, 2026 or 2026-01-01
        self.effective_date_pattern = re.compile(r'Effective Date:\s*([A-Za-z0-9,\s-]+)')
        # Regex to find scope statement in header
        self.scope_pattern = re.compile(r'Scope:\s*([A-Za-z0-9,\s\.\(\)-]+)')

    def chunk_document(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Parses a Markdown file and yields structure-aware chunks grouped by headings (H2/H3).
        Each chunk contains the text content and metadata (document, section, rule_id, effective_date, policy_scope).
        """
        filename = os.path.basename(filepath)
        
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Parse effective date from document header
        eff_date_match = self.effective_date_pattern.search(content)
        effective_date = eff_date_match.group(1).strip() if eff_date_match else "2026-01-01"
        
        # Parse scope from document header
        scope_match = self.scope_pattern.search(content)
        policy_scope = scope_match.group(1).strip() if scope_match else "Corporate"
        
        # Split document by markdown headings: #, ##, ###
        # We split on ## or ###, keeping the headers in the text.
        lines = content.splitlines()
        
        chunks = []
        current_section = "Header"
        current_paragraphs = []
        
        for line in lines:
            if line.startswith("## ") or line.startswith("### "):
                # Save previous chunk if it has content
                if current_paragraphs:
                    chunk_text = "\n".join(current_paragraphs).strip()
                    if chunk_text:
                        chunks.append(self._create_chunk_dict(
                            filename, current_section, chunk_text, effective_date, policy_scope
                        ))
                
                # Start new section
                current_section = line.replace("#", "").strip()
                current_paragraphs = [line] # Keep heading in the text chunk for context!
            else:
                current_paragraphs.append(line)
                
        # Append final chunk
        if current_paragraphs:
            chunk_text = "\n".join(current_paragraphs).strip()
            if chunk_text:
                chunks.append(self._create_chunk_dict(
                    filename, current_section, chunk_text, effective_date, policy_scope
                ))
                
        return chunks

    def _create_chunk_dict(self, filename: str, section: str, text: str, effective_date: str, policy_scope: str) -> Dict[str, Any]:
        # Extract rule ID if present in the chunk text
        rule_match = self.rule_id_pattern.search(text)
        rule_id = rule_match.group(0) if rule_match else None
        
        return {
            "text": f"Document: {filename}\nSection: {section}\nScope: {policy_scope}\nEffective Date: {effective_date}\n\n{text}",
            "metadata": {
                "document": filename,
                "section": section,
                "rule_id": rule_id,
                "effective_date": effective_date,
                "policy_scope": policy_scope
            }
        }

if __name__ == "__main__":
    # Test on one of the policies we generated
    test_path = "backend/data/knowledge_base/expense_policy.md"
    if os.path.exists(test_path):
        chunker = Chunker()
        res = chunker.chunk_document(test_path)
        print(f"Split {test_path} into {len(res)} chunks.")
        print("\nFirst chunk preview:")
        print(res[0])
    else:
        print(f"Test file {test_path} not found.")

# Whenever the code sees a line starting with ##  (H2) or ###  (H3), 
# it treats that as the starting point of a new chunk. It puts that header
#  into the chunk, gathers all the regular text below it,
#  and only stops when it hits the next H2 or H3.