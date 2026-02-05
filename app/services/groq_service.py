import requests
import json
import logging
import re
from flask import current_app

logger = logging.getLogger(__name__)


def extract_json(text: str):
    """
    Extract a valid JSON object from LLM output.
    """
    text = text.strip()

    # Try full parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Extract JSON object
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        return json.loads(match.group())

    raise json.JSONDecodeError("No valid JSON found", text, 0)


class GroqService:
    def __init__(self):
        self.api_key = current_app.config["GROQ_API_KEY"]
        self.endpoint = current_app.config["GROQ_API_ENDPOINT"]
        self.model = current_app.config["GROQ_MODEL"]
        self.timeout = current_app.config["GROQ_TIMEOUT"]
        self.max_retries = 3

        logger.info("GroqService initialized successfully")

    def generate_career_path(self, career_name, experience_level, time_horizon):
        prompt = f"""
You MUST return a JSON OBJECT that EXACTLY matches the schema below.

Rules:
- ALL keys MUST exist
- If data is unknown, return empty array []
- Do NOT omit keys
- Do NOT add extra keys
- Do NOT add explanations
- Do NOT use markdown

JSON SCHEMA (STRICT):

{{
  "career_name": "{career_name}",
  "required_skills": [string],
  "learning_timeline": {{
    "months_0_3": [string],
    "months_3_6": [string],
    "months_6_12": [string]
  }},
  "recommended_courses": [
    {{
      "title": string,
      "platform": string,
      "duration_weeks": number,
      "level": string
    }}
  ],
  "potential_roles": [string],
  "career_progression": [string]
}}

Context:
Career: {career_name}
Experience level: {experience_level}
Time horizon: {time_horizon}

Return ONLY the JSON object.
"""
        return self._call_groq_api(prompt)

    def generate_course_recommendations(
        self,
        current_skills,
        target_role,
        learning_style,
        time_availability,
        budget_preference
    ):
        """
        Generate structured course recommendations for a user.

        The model MUST return a JSON object with a "recommendations" array.
        Each element should be a course object with the following shape:

        {
          "title": string,
          "platform": string,
          "difficulty": string,
          "duration_hours": number,
          "skills_gained": [string],
          "description": string
        }
        """
        skills_str = ", ".join(current_skills) if isinstance(current_skills, list) else str(current_skills or "")

        prompt = f"""
You MUST return a JSON OBJECT that contains a top-level "recommendations" array.

JSON SCHEMA (STRICT):
{{
  "recommendations": [
    {{
      "title": string,
      "platform": string,
      "difficulty": string,
      "duration_hours": number,
      "skills_gained": [string],
      "description": string
    }}
  ]
}}

Context:
- Current skills: {skills_str}
- Target role: {target_role}
- Learning style: {learning_style}
- Time available (hours/week): {time_availability}
- Budget preference: {budget_preference}

Rules:
- Return ONLY the JSON object.
- All keys above must exist for every course object.
- If a value is unknown, use an empty string, 0, or [] as appropriate.
"""
        return self._call_groq_api(prompt)

    def generate_job_market_insights(self, role, region, experience_level):
        """
        Generate structured job market insights for a given role/region/experience level.

        The model MUST return a JSON object with the following shape:

        {
          "summary": string,
          "top_skills": [string],
          "top_locations": [string],
          "salary_ranges": [string],
          "common_job_titles": [string],
          "market_outlook": string
        }
        """
        prompt = f"""
You MUST return a JSON OBJECT that EXACTLY matches the schema below.

JSON SCHEMA (STRICT):
{{
  "summary": string,
  "top_skills": [string],
  "top_locations": [string],
  "salary_ranges": [string],
  "common_job_titles": [string],
  "market_outlook": string
}}

Context:
- Role: {role}
- Region: {region}
- Experience level: {experience_level}

Rules:
- Return ONLY the JSON object.
- All keys above must exist.
- If a value is unknown, use an empty string "" or [] as appropriate.
"""
        return self._call_groq_api(prompt)

    def _call_groq_api(self, prompt):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a STRICT JSON generator. "
                    "You must follow the schema exactly. "
                    "Missing keys are NOT allowed."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                payload = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.3,
                    "max_tokens": 1200
                }

                response = requests.post(
                    self.endpoint,
                    headers=headers,
                    json=payload,
                    timeout=self.timeout
                )

                response.raise_for_status()

                content = response.json()["choices"][0]["message"]["content"]
                json_data = extract_json(content)

                return {
                    "success": True,
                    "data": json_data
                }

            except json.JSONDecodeError as e:
                last_error = e
                logger.warning(
                    f"Invalid JSON from Groq (attempt {attempt}/{self.max_retries}): {e}"
                )
                continue

            except requests.exceptions.RequestException as e:
                logger.error(f"Groq API error: {e}")
                return {"success": False, "error": "Groq API unavailable"}

        logger.error(f"Groq failed after retries: {last_error}")
        return {"success": False, "error": "Invalid AI response format"}
