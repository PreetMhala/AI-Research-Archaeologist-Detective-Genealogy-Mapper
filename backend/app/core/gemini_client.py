"""Gemini AI client for reasoning and vision tasks."""
import google.generativeai as genai
from typing import Optional, List
import json

from app.core.config import get_settings


class GeminiClient:
    """Client for interacting with Gemini 3 API."""
    
    def __init__(self):
        settings = get_settings()
        genai.configure(api_key=settings.google_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)
        self.vision_model = genai.GenerativeModel(settings.gemini_vision_model)
    
    async def generate_content(self, prompt: str):
        """
        Generate content using Gemini.
        This is a general-purpose wrapper for the chatbot.
        """
        return self.model.generate_content(prompt)
    
    async def extract_dna(self, text: str) -> dict:
        """
        Extract the 'DNA Fingerprint' from a paper's text including domain classification.
        Returns: {
            "villain": ..., "hero": ..., "outcome": ..., "key_concepts": [...],
            "domain": "LLM|CV|VLM|Audio|Multimodal",
            "sub_domain": ...,
            "topic_weights": {"topic": 0.0-1.0, ...}
        }
        """
        prompt = f"""You are a research paper analyst specializing in AI/ML papers. Extract the 'DNA Fingerprint' and classify this paper.

PAPER TEXT:
{text[:15000]}  # Limit to avoid token overflow

EXTRACT THE FOLLOWING (be specific and technical):

1. **THE VILLAIN (Problem)**: What specific limitation or problem is this paper attacking? 
   - Be precise (e.g., "Quadratic complexity of self-attention" not just "slow models")

2. **THE HERO (Method)**: What is the proposed solution/method?
   - Name the specific technique or architecture

3. **THE OUTCOME (Results)**: What are the key quantitative results?
   - Include metrics, percentages, comparisons to baselines

4. **KEY CONCEPTS**: List 3-5 core technical concepts/techniques used.

5. **DOMAIN CLASSIFICATION**:
   - PRIMARY DOMAIN (choose one): LLM, CV, VLM, Audio, Multimodal
     * LLM = Language models, NLP, text generation, transformers for text
     * CV = Computer vision, image classification, object detection, segmentation
     * VLM = Vision-language, image captioning, visual QA, text-to-image
     * Audio = Speech recognition, TTS, music generation, audio processing
     * Multimodal = Multiple modalities, native multimodal models

6. **SUB-DOMAIN**: The specific area within the domain. Examples:
   - LLM: Architecture, Training, Alignment, Prompting, Reasoning
   - CV: Classification, Detection, Segmentation, Generation
   - VLM: Pretraining, Generation, Few-Shot, Instruction-Following
   - Audio: Recognition, Synthesis, Generation

7. **TOPIC WEIGHTS**: Assign weights (0.0-1.0) to relevant topics based on how central they are:
   - transformers, attention, cnn, diffusion, rlhf, vision, language, audio, speech
   - generation, classification, detection, segmentation, pretraining, finetuning
   - contrastive, self_supervised, few_shot, zero_shot, multimodal, efficiency

Respond ONLY in this exact JSON format:
{{
    "villain": "description of the problem",
    "hero": "description of the solution",
    "outcome": "key results and improvements",
    "key_concepts": ["concept1", "concept2", "concept3"],
    "domain": "LLM|CV|VLM|Audio|Multimodal",
    "sub_domain": "specific area",
    "topic_weights": {{
        "transformers": 0.9,
        "attention": 0.8,
        "language": 0.7
    }}
}}
"""
        response = self.model.generate_content(prompt)
        try:
            # Clean the response and parse JSON
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            result = json.loads(text.strip())
            # Ensure required fields have defaults
            result.setdefault("domain", "LLM")
            result.setdefault("sub_domain", "General")
            result.setdefault("topic_weights", {})
            return result
        except json.JSONDecodeError:
            return {
                "villain": "Could not extract",
                "hero": "Could not extract", 
                "outcome": "Could not extract",
                "key_concepts": [],
                "domain": "LLM",
                "sub_domain": "General",
                "topic_weights": {}
            }
    
    async def judge_relationship(
        self, 
        new_paper_text: str, 
        candidate_text: str,
        new_paper_title: str,
        candidate_title: str
    ) -> dict:
        """
        Determine the relationship between two papers.
        Returns: {"edge_type": ..., "label": ..., "evidence": ..., "confidence": ...}
        """
        prompt = f"""You are a research genealogist. Analyze the relationship between these two papers.

NEW PAPER: "{new_paper_title}"
{new_paper_text[:8000]}

---

CANDIDATE ANCESTOR: "{candidate_title}"
{candidate_text[:8000]}

---

DETERMINE THE RELATIONSHIP:

1. **RELATIONSHIP TYPE** (choose one):
   - "extends": New paper directly builds upon the candidate's method
   - "refutes": New paper contradicts or disproves the candidate
   - "optimizes": New paper improves efficiency/performance of candidate's approach
   - "inspiration": New paper borrows concepts but applies to different domain
   - "concurrent": Similar work published around the same time
   - "none": No meaningful relationship

2. **LABEL**: A human-readable description of the relationship (1 sentence)
   Example: "Replaces RNN layers with self-attention mechanism"

3. **EVIDENCE**: Where in the new paper is this relationship established?
   Example: "Section 3.1, Equation 4"

4. **CONFIDENCE**: How confident are you? (0.0 to 1.0)

Respond ONLY in this exact JSON format:
{{
    "edge_type": "extends|refutes|optimizes|inspiration|concurrent|none",
    "label": "description of relationship",
    "evidence": "where the proof is found",
    "confidence": 0.85
}}
"""
        response = self.model.generate_content(prompt)
        try:
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            return json.loads(text.strip())
        except json.JSONDecodeError:
            return {
                "edge_type": "unknown",
                "label": "Could not determine relationship",
                "evidence": None,
                "confidence": 0.0
            }
    
    async def find_missing_links(
        self, 
        start_paper: str, 
        end_paper: str, 
        candidate_abstracts: List[dict]
    ) -> List[str]:
        """
        Use long context to find bridge papers between two points in history.
        Returns list of paper IDs that form the bridge.
        """
        abstracts_text = "\n\n".join([
            f"PAPER {i+1} (ID: {c['id']}): {c['title']}\nYear: {c['year']}\nAbstract: {c['abstract']}"
            for i, c in enumerate(candidate_abstracts)
        ])
        
        prompt = f"""You are reconstructing the history of AI research.

START PAPER (OLDER):
{start_paper}

END PAPER (NEWER):
{end_paper}

---

CANDIDATE BRIDGE PAPERS:
{abstracts_text}

---

TASK: Find the 2-4 papers that best bridge the evolution from START to END.
These should represent key stepping stones in the intellectual lineage.

Respond ONLY with a JSON array of paper IDs in chronological order:
["paper_id_1", "paper_id_2", "paper_id_3"]

If no papers form a meaningful bridge, respond with: []
"""
        response = self.model.generate_content(prompt)
        try:
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            return json.loads(text.strip())
        except json.JSONDecodeError:
            return []
    
    async def analyze_chart(self, image_bytes: bytes, context: str = "") -> dict:
        """
        Use Gemini Vision to extract data from charts/tables.
        Returns structured data about the visual.
        """
        prompt = f"""Analyze this chart/table from a research paper.

{f'Context: {context}' if context else ''}

Extract:
1. **TYPE**: Is this a bar chart, line graph, table, or diagram?
2. **KEY_FINDING**: What is the main takeaway?
3. **DATA_POINTS**: List the most important numerical values
4. **COMPARISON**: If comparing methods, which performs best?

Respond in JSON format:
{{
    "type": "bar_chart|line_graph|table|diagram",
    "key_finding": "description",
    "data_points": {{"method_name": value}},
    "best_performer": "name of best method"
}}
"""
        response = self.vision_model.generate_content([prompt, {"mime_type": "image/png", "data": image_bytes}])
        try:
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            return json.loads(text.strip())
        except json.JSONDecodeError:
            return {"error": "Could not parse chart"}


# Singleton instance
_gemini_client: Optional[GeminiClient] = None


def get_gemini_client() -> GeminiClient:
    """Get or create the Gemini client singleton."""
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client
