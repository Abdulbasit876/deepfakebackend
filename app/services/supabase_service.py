from supabase import create_client, Client

class SupabaseService:
    def __init__(self, url, service_key):
        self.supabase: Client = create_client(url, service_key)

    def upload_file_bytes(self, bucket_name, file_path, file_bytes, mime_type):
        try:
            self.supabase.storage.from_(bucket_name).upload(
                path=file_path,
                file=file_bytes,
                file_options={"content-type": mime_type, "x-upsert": "true"}
            )
            return self.supabase.storage.from_(bucket_name).get_public_url(file_path)
        except Exception as e:
            raise Exception(f"Supabase Storage Upload Failure: {str(e)}")

    def save_detection_report(self, user_id, media_type, media_url, report_data):
        payload = {
            "user_id": user_id,
            "media_type": media_type,
            "media_url": media_url,
            "ai_percentage": report_data['ai_percentage'],
            "human_percentage": report_data['human_percentage'],
            "detected_source": report_data['detected_source']
        }
        try:
            res = self.supabase.table("detection_reports").insert(payload).execute()
            return res.data
        except Exception as e:
            raise Exception(f"Supabase DB Insertion Failure: {str(e)}")

    def get_user_history(self, user_id):
        try:
            res = self.supabase.table("detection_reports")\
                .select("*")\
                .eq("user_id", user_id)\
                .order("created_at", desc=True)\
                .execute()
            return res.data
        except Exception as e:
            raise Exception(f"Supabase History Query Failure: {str(e)}")