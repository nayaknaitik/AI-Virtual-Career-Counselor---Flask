import requests
import json
import logging
from flask import current_app

logger = logging.getLogger(__name__)

class GroqService:
    def __init__(self):
        self.api_key = current_app.config['GROQ_API_KEY']
        self.endpoint = current_app.config['GROQ_API_ENDPOINT']
        self.model = current_app.config['GROQ_MODEL']
        self.timeout = current_app.config['GROQ_TIMEOUT']
        logger.error(f"GROQ_API_KEY value seen by Flask: {self.api_key}")

    
    def generate_career_path(self, career_name, experience_level, time_horizon):
        """Generate career path using Groq API"""
        prompt = f"""
        Generate a detailed career roadmap for becoming a {career_name} 
        with {experience_level} experience in {time_horizon}.
        
        Include in JSON format:
        1. required_skills: List of 5-8 key skills
        2. learning_timeline: Object with months_0_3, months_3_6, months_6_12 (arrays of skills/topics)
        3. recommended_courses: List of 5 courses with title, platform, duration_weeks, level, skills_covered
        4. potential_roles: List of related job roles
        5. career_progression: Array showing career progression path
        
        Return ONLY valid JSON, no markdown or explanations.
        """
        
        return self._call_groq_api(prompt)
    
    def generate_course_recommendations(self, current_skills, target_role, learning_style, time_availability, budget_preference):
        """Generate course recommendations"""
        skills_str = ', '.join(current_skills) if isinstance(current_skills, list) else current_skills
        
        prompt = f"""
        Recommend 5-7 courses for someone with skills: {skills_str}
        aiming to become a {target_role}.
        Learning style: {learning_style}
        Time available: {time_availability} hours/week
        Budget: {budget_preference}
        
        Return JSON array 'recommendations' with each course having:
        - rank: number (1-7)
        - title: course name
        - platform: platform name (Coursera, Udemy, edX, etc.)
        - duration_hours: number
        - difficulty: Beginner/Intermediate/Advanced
        - cost: price estimate
        - estimated_rating: number (1-5)
        - url: example URL
        - why_recommended: brief explanation
        - skills_gained: array of skills
        - time_to_complete_weeks: number
        - matches_learning_style: boolean
        
        Also include:
        - learning_path_summary: object with phase_1, phase_2, phase_3, capstone
        - total_estimated_hours: number
        - weeks_to_complete: number
        - estimated_total_cost: string
        
        Return ONLY valid JSON, no markdown.
        """
        
        return self._call_groq_api(prompt)
    
    def generate_job_market_insights(self, role, region, experience_level):
        """Generate job market analysis"""
        prompt = f"""
        Analyze the job market for {role} in {region} at {experience_level} level.
        
        Provide JSON with:
        1. demand_analysis: object with current_level, year_over_year_growth, trend, market_insight
        2. in_demand_skills: List of 5 objects with skill, demand_rank, salary_impact_percent, prevalence
        3. salary_ranges: object with currency, entry_level_min/avg/max, mid_level_min/avg/max, senior_level_min/avg/max
        4. job_availability: object with active_listings, source, roles_available (array)
        5. growth_trajectory: object with year_1, year_2, year_3
        6. top_hiring_companies: array of 10 company names
        7. regional_opportunities: object with key regions and descriptions
        8. recommendations_for_success: array of 5 recommendations
        
        Return ONLY valid JSON, no markdown.
        """
        
        return self._call_groq_api(prompt)
    
    def _call_groq_api(self, prompt):
        """Call Groq API with error handling"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a career counselor and job market analyst. Respond with valid JSON only. Do not include markdown code blocks or any text outside the JSON."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 1024
            }
            
            response = requests.post(
                self.endpoint,
                headers=headers,
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # Clean up markdown if present
            content = content.strip()
            if content.startswith('```json'):
                content = content.replace('```json', '', 1)
            if content.startswith('```'):
                content = content.replace('```', '', 1)
            if content.endswith('```'):
                content = content.rsplit('```', 1)[0]
            content = content.strip()
            
            # Parse JSON from response
            json_data = json.loads(content)
            
            return {"success": True, "data": json_data}
            
        except requests.exceptions.Timeout:
            logger.error("Groq API timeout")
            return {"success": False, "error": "API response timeout"}
        except requests.exceptions.RequestException as e:
            logger.error(f"Groq API error: {str(e)}")
            return {"success": False, "error": "Groq API unavailable"}

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON from Groq API: {e}")
            return {"success": False, "error": "Invalid API response"}
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return {"success": False, "error": "Unexpected error occurred"}

