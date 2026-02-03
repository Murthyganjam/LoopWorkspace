import json
import os
import uuid
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
SOWS_FILE = os.path.join(DATA_DIR, 'sows.json')
TEMPLATES_FILE = os.path.join(DATA_DIR, 'templates.json')

class DataManager:
    def __init__(self):
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        if not os.path.exists(SOWS_FILE):
            with open(SOWS_FILE, 'w') as f:
                json.dump([], f)
        if not os.path.exists(TEMPLATES_FILE):
            with open(TEMPLATES_FILE, 'w') as f:
                json.dump({}, f)

    def load_templates(self):
        try:
            with open(TEMPLATES_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def save_templates(self, templates):
        with open(TEMPLATES_FILE, 'w') as f:
            json.dump(templates, f, indent=4)

    def load_sows(self):
        try:
            with open(SOWS_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def save_sow(self, sow_data):
        sows = self.load_sows()

        # If it's a new SOW (no ID), generate one
        if 'id' not in sow_data or not sow_data['id']:
            sow_data['id'] = str(uuid.uuid4())
            sow_data['created_at'] = datetime.now().isoformat()
            sow_data['status'] = 'Draft'
            sows.append(sow_data)
        else:
            # Update existing
            for i, s in enumerate(sows):
                if s['id'] == sow_data['id']:
                    sow_data['updated_at'] = datetime.now().isoformat()
                    sows[i] = sow_data
                    break
            else:
                # ID provided but not found? Append as new (safety fallback)
                sows.append(sow_data)

        with open(SOWS_FILE, 'w') as f:
            json.dump(sows, f, indent=4)
        return sow_data

    def get_sow_by_id(self, sow_id):
        sows = self.load_sows()
        for s in sows:
            if s['id'] == sow_id:
                return s
        return None

    def update_sow_status(self, sow_id, new_status, actor_comment=None):
        sows = self.load_sows()
        updated = False
        for s in sows:
            if s['id'] == sow_id:
                s['status'] = new_status
                if 'history' not in s:
                    s['history'] = []
                s['history'].append({
                    'status': new_status,
                    'timestamp': datetime.now().isoformat(),
                    'comment': actor_comment
                })
                updated = True
                break

        if updated:
            with open(SOWS_FILE, 'w') as f:
                json.dump(sows, f, indent=4)
        return updated
