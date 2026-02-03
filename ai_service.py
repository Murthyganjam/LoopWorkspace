import random

class AIService:
    def generate_content(self, section_name, bullet_points):
        """
        Simulates expanding bullet points into professional content.
        """
        intro_phrases = [
            f"To successfully execute the {section_name}, the vendor will:",
            f"The following provisions define the scope of the {section_name}:",
            "This section outlines the key obligations and deliverables:"
        ]

        # Simulate processing delay? No need for now.

        expanded_text = random.choice(intro_phrases) + "\n\n"

        lines = bullet_points.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Remove existing bullets if any
            clean_line = line.lstrip('-*•').strip()

            # Artificial "expansion"
            expanded_text += f"- **{clean_line}**: The Vendor shall be responsible for ensuring that {clean_line.lower()} is executed in accordance with industry best practices and client standards. This includes all necessary preparation, execution, and verification steps.\n"

        return expanded_text

    def validate_compliance(self, text):
        """
        Simulates checking for co-employment risks.
        """
        risky_words = ["supervise", "train", "attendance", "performance review", "discipline", "hire", "fire", "employee"]

        found_risks = []
        lower_text = text.lower()

        for word in risky_words:
            if word in lower_text:
                found_risks.append(word)

        report = {
            "compliant": len(found_risks) == 0,
            "issues": found_risks,
            "suggestion": ""
        }

        if found_risks:
            report["suggestion"] = f"Found potential co-employment risks: {', '.join(found_risks)}. Please rephrase to focus on deliverables rather than personnel control."
        else:
            report["suggestion"] = "Content appears compliant with standard contractor engagement policies."

        return report
