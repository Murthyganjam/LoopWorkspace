import unittest
import os
import shutil
import json
from data_manager import DataManager

class TestSOWWorkflow(unittest.TestCase):

    def setUp(self):
        # Create a temporary data directory for testing
        self.test_dir = 'smart_sow_tool/test_data'
        if not os.path.exists(self.test_dir):
            os.makedirs(self.test_dir)

        # Mock the paths in DataManager logic by monkey patching or
        # easier: just use the DataManager but we need to ensure it uses our test files
        # Since DataManager uses hardcoded paths (bad practice usually, but fine for this prototype),
        # we will back up the real files and restore them later.

        self.real_data_dir = 'smart_sow_tool/data'
        self.backup_dir = 'smart_sow_tool/data_backup'

        if os.path.exists(self.real_data_dir):
            shutil.move(self.real_data_dir, self.backup_dir)

        # Re-create empty data dir
        os.makedirs(self.real_data_dir)

        self.dm = DataManager() # This will init the files in the new real_data_dir

    def tearDown(self):
        # Clean up test data
        if os.path.exists(self.real_data_dir):
            shutil.rmtree(self.real_data_dir)

        # Restore real data
        if os.path.exists(self.backup_dir):
            shutil.move(self.backup_dir, self.real_data_dir)

    def test_workflow_lifecycle(self):
        print("\nTesting SOW Lifecycle...")

        # 1. Create SOW (Hiring Manager)
        sow_data = {
            "title": "Test Project Alpha",
            "template": "Managed Project",
            "content": {"Scope": "Do work"},
            "author": "Tester"
        }
        saved_sow = self.dm.save_sow(sow_data)

        self.assertIsNotNone(saved_sow.get('id'))
        self.assertEqual(saved_sow['status'], 'Draft')
        sow_id = saved_sow['id']
        print(f" -> Created SOW {sow_id} in Draft")

        # 2. Submit to Supplier
        # In the app, this sets status to 'Pending Supplier'
        saved_sow['status'] = 'Pending Supplier'
        self.dm.save_sow(saved_sow)

        reloaded = self.dm.get_sow_by_id(sow_id)
        self.assertEqual(reloaded['status'], 'Pending Supplier')
        print(" -> Submitted to Supplier")

        # 3. Supplier Accepts
        self.dm.update_sow_status(sow_id, 'Pending Approval', "Looks good")
        reloaded = self.dm.get_sow_by_id(sow_id)
        self.assertEqual(reloaded['status'], 'Pending Approval')
        self.assertEqual(reloaded['history'][-1]['comment'], "Looks good")
        print(" -> Supplier Accepted")

        # 4. Approver Approves
        self.dm.update_sow_status(sow_id, 'Active', "Approved")
        reloaded = self.dm.get_sow_by_id(sow_id)
        self.assertEqual(reloaded['status'], 'Active')
        print(" -> Management Approved. SOW is Active.")

if __name__ == '__main__':
    unittest.main()
