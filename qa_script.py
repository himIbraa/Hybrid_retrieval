"""
Question-Answer Script for NGBSS Retrieval Pipeline
===================================================
Team: 511-kenderhein
Category: guide

Input format:
{
  "equipe": "NomDeLEquipe",
  "question": {
    "ID categorie": {
      "ID question": "question"
    }
  }
}

Output format:
{
  "equipe": "NomDeLEquipe",
  "reponses": {
    "ID categorie": {
      "ID question": "Réponse"
    }
  }
}
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from scripts.retrieval_function import retrieve


def process_questions(input_data: dict) -> dict:
    """
    Process questions and generate answers using retrieval.
    
    Args:
        input_data: Input JSON with team name and questions
        
    Returns:
        Output JSON with team name and responses
    """
    equipe = input_data.get("equipe", "511-kenderhein")
    questions = input_data.get("question", {})
    
    output = {
        "equipe": equipe,
        "reponses": {}
    }
    
    for category_id, category_questions in questions.items():
        output["reponses"][category_id] = {}
        
        for question_id, question_text in category_questions.items():
            print(f"Processing [{category_id}][{question_id}]: {question_text[:50]}...")
            
            # Retrieve answer using our pipeline
            result = retrieve(question_text, top_k=1)
            
            # Build the response from retrieval
            if result["retrieved_documents"]:
                doc = result["retrieved_documents"][0]
                retrieval_info = result["retrieval_info"]
                
                # Format response with guide info
                response = f"""Guide: {doc['title']}
Section: {retrieval_info.get('section_title', 'N/A')}
Résumé: {doc['summary']}

Prérequis:
{chr(10).join('- ' + p for p in doc.get('prerequisites', []))}

Étapes:"""
                
                # Add steps from the relevant section
                for section in doc.get('sections', []):
                    if section.get('section_title') == retrieval_info.get('section_title'):
                        for step in section.get('steps', []):
                            response += f"\n{step['step_number']}. {step['action']}: {step['details']}"
                        break
                else:
                    # If no matching section, use first section
                    if doc.get('sections'):
                        first_section = doc['sections'][0]
                        response += f"\n[Section: {first_section.get('section_title', 'N/A')}]"
                        for step in first_section.get('steps', []):
                            response += f"\n{step['step_number']}. {step['action']}: {step['details']}"
                
                response += f"\n\nDocument: {doc.get('s3_key', 'N/A')}"
                
            else:
                response = "Aucune réponse trouvée."
            
            output["reponses"][category_id][question_id] = response
    
    return output


def main():
    """Main entry point"""
    # Default input for testing
    default_input = {
        "equipe": "511-kenderhein",
        "question": {
            "guide": {
                "1": "Comment faire une recharge par bon de commande?"
            }
        }
    }
    
    # Check for input file argument
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        print(f"Loading input from: {input_file}")
        with open(input_file, 'r', encoding='utf-8') as f:
            input_data = json.load(f)
    else:
        print("No input file provided. Using default test input.")
        input_data = default_input
    
    print(f"\nTeam: {input_data.get('equipe')}")
    print(f"Categories: {list(input_data.get('question', {}).keys())}")
    print("="*60)
    
    # Process questions
    output = process_questions(input_data)
    
    # Determine output file
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    else:
        output_file = "output_reponses.json"
    
    # Save output
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print("="*60)
    print(f"Output saved to: {output_file}")
    
    # Also print output
    print("\nOutput:")
    print(json.dumps(output, ensure_ascii=False, indent=2))
    
    return output


if __name__ == "__main__":
    main()
