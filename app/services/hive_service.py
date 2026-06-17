import requests
import json
import base64

class HiveService:
    def __init__(self, api_key):
        """
        Initialize Hive AI Service with Unified Endpoint and Headers
        """
        self.url = "https://api.thehive.ai/api/v3/hive/ai-generated-and-deepfake-content-detection"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    def _parse_hive_response(self, response_data, media_type="image"):
        """
        Universal Parser for Image, Video, and Audio Responses.
        Normalizes outputs to standard Flutter-friendly format.
        """
        ai_percentage = 0.0
        human_percentage = 0.0
        detected_source = "UNKNOWN"
        highest_source_score = 0.0

        if 'output' not in response_data or len(response_data['output']) == 0:
            return self._get_default_response()

        outputs = response_data['output']

        # VIDEO PROCESSING (Loop through frames if video)
        if media_type == "video":
            max_ai_frame_score = 0.0
            max_human_frame_score = 0.0
            
            for frame in outputs:
                classes_list = frame.get('classes', [])
                for item in classes_list:
                    class_name = item.get('class', '')
                    score = item.get('value', 0.0) * 100

                    if class_name in ['ai_generated', 'deepfake']:
                        max_ai_frame_score = max(max_ai_frame_score, score)
                    elif class_name == 'not_ai_generated':
                        max_human_frame_score = max(max_human_frame_score, score)
                    elif class_name not in ['none', 'inconclusive', 'ai_generated_audio', 'not_ai_generated_audio']:
                        if score > highest_source_score:
                            highest_source_score = score
                            detected_source = class_name.upper()

            ai_percentage = max_ai_frame_score
            human_percentage = max_human_frame_score

        # IMAGE & AUDIO PROCESSING (Single structure output)
        else:
            classes_list = outputs[0].get('classes', [])
            for item in classes_list:
                class_name = item.get('class', '')
                score = item.get('value', 0.0) * 100

                # Check based on Media Type
                if media_type == "audio":
                    if class_name == 'ai_generated_audio':
                        ai_percentage = score
                    elif class_name == 'not_ai_generated_audio':
                        human_percentage = score
                else:  # Image
                    if class_name == 'ai_generated':
                        ai_percentage = score
                    elif class_name == 'not_ai_generated':
                        human_percentage = score
                    elif class_name not in ['none', 'inconclusive', 'deepfake', 'ai_generated_audio', 'not_ai_generated_audio']:
                        if score > highest_source_score:
                            highest_source_score = score
                            detected_source = class_name.upper()

        # Fail-safe / Normalization logic for source mappings
        if detected_source != "UNKNOWN" and ai_percentage == 0.0 and highest_source_score > 50:
            ai_percentage = highest_source_score

        # Clean source naming for frontend display
        detected_source = self._clean_source_name(detected_source)

        # Ensure values balance up to ~100% cleanly
        if ai_percentage > 0.0 and human_percentage == 0.0:
            human_percentage = max(0.0, 100.0 - ai_percentage)
        elif human_percentage > 0.0 and ai_percentage == 0.0:
            ai_percentage = max(0.0, 100.0 - human_percentage)

        return {
            "ai_percentage": round(ai_percentage, 2),
            "human_percentage": round(human_percentage, 2),
            "detected_source": detected_source
        }

    def _clean_source_name(self, source):
        """Formats raw engine names into beautifully readable titles."""
        if "GPTIMAGE" in source or source == "4O":
            return "CHATGPT (DALL-E)"
        if "STABLEDIFFUSION" in source:
            return "STABLE DIFFUSION"
        if "BINGIMAGE" in source:
            return "BING AI"
        if source in ["SORA", "SORA2"]:
            return "OPENAI SORA (VIDEO)"
        if source in ["PIKA", "RUNWAY", "KLING", "LUMA"]:
            return f"{source} (AI VIDEO GENERATOR)"
        return source

    def _get_default_response(self):
        return {"ai_percentage": 0.0, "human_percentage": 100.0, "detected_source": "UNKNOWN"}

    # ==================== EXTERNAL API METHODS ====================

    def analyze_image(self, file_bytes):
        """Analyze Image using raw bytes data"""
        base64_string = base64.b64encode(file_bytes).decode('utf-8')
        payload = {"media_metadata": True, "input": [{"media_base64": base64_string}]}
        res = requests.post(self.url, headers=self.headers, data=json.dumps(payload), timeout=60)
        
        if res.status_code == 200:
            return self._parse_hive_response(res.json(), media_type="image")
        raise Exception(f"Hive Image API Error: {res.text}")

    def analyze_video(self, file_bytes):
        """Analyze Video using raw bytes data"""
        base64_string = base64.b64encode(file_bytes).decode('utf-8')
        payload = {"media_metadata": True, "input": [{"media_base64": base64_string}]}
        # Videos can take longer to process, hence timeout=120
        res = requests.post(self.url, headers=self.headers, data=json.dumps(payload), timeout=120)
        
        if res.status_code == 200:
            return self._parse_hive_response(res.json(), media_type="video")
        raise Exception(f"Hive Video API Error: {res.text}")

    def analyze_audio(self, file_bytes):
        """Analyze Audio using raw bytes data"""
        base64_string = base64.b64encode(file_bytes).decode('utf-8')
        payload = {"media_metadata": True, "input": [{"media_base64": base64_string}]}
        res = requests.post(self.url, headers=self.headers, data=json.dumps(payload), timeout=60)
        
        if res.status_code == 200:
            return self._parse_hive_response(res.json(), media_type="audio")
        raise Exception(f"Hive Audio API Error: {res.text}")