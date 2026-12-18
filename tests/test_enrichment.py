"""Validate that automated enrichment cannot publish pending suggestions."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bot import enrich, approve_enrichment


class TestEnrichment(unittest.TestCase):
    def test_pending_does_not_publish_but_explicit_approval_can(self):
        with tempfile.TemporaryDirectory() as directory:
            tools = Path(directory) / 'tools.json'
            queue = Path(directory) / 'queue.json'
            original = [{"id":"example","name":"Example","category":"AI Audio","status":"approved","url":"https://example.com/"}]
            tools.write_text(json.dumps(original), encoding='utf-8')
            with patch.object(enrich, 'TOOLS_PATH', tools), patch.object(enrich, 'OUTPUT_PATH', queue):
                enrich.main()
            suggested = json.loads(queue.read_text(encoding='utf-8'))
            self.assertEqual(suggested[0]['review_status'], 'pending')
            with patch.object(approve_enrichment, 'TOOLS_PATH', tools), patch.object(approve_enrichment, 'QUEUE_PATH', queue):
                approve_enrichment.main()
                self.assertEqual(json.loads(tools.read_text(encoding='utf-8')), original)
                suggested[0]['review_status'] = 'approved'
                queue.write_text(json.dumps(suggested), encoding='utf-8')
                approve_enrichment.main()
            record = json.loads(tools.read_text(encoding='utf-8'))[0]
            self.assertEqual(record['features'], suggested[0]['proposed']['features'])
            self.assertEqual(record['best_for'], suggested[0]['proposed']['best_for'])
