"""Model identity, offline behavior and translations for the V2 family."""
import json
from pathlib import Path
import re
import unittest

from custom_components.bluetti_local.local_dns import BROKER_NAMES
from custom_components.bluetti_local.protocol import Protocol
from test_protocol import connect_packet, packet, prelude, publish, report
from test_discovery import full_reports


class V2Tests(unittest.TestCase):
    def setUp(self):
        self.samples = []
        self.models = []
        self.p = Protocol(self.samples.append, expected_serial='123456789', on_model=self.models.append)
        self.p.feed(connect_packet())

    def test_premium_prelude_fragmented_reports_and_single_model_update(self):
        self.p.feed(prelude(2, b'PR30V2&123456789'))
        for data in full_reports(1, 'PR30V2'):
            for octet in publish(data, 'PR30V2'):
                self.assertEqual(self.p.feed(bytes([octet])), [])
        self.assertEqual(self.models, ['PR30V2'])
        self.assertEqual(len(self.samples), 1)

    def test_model_cannot_change_between_fragments(self):
        self.p.feed(publish(report(), 'PR30V2'))
        with self.assertRaises(ValueError):
            self.p.feed(publish(report(start=1300, values={1314: 2300})))
        self.assertEqual(self.samples, [])
        self.assertEqual(self.models, ['PR30V2'])

    def test_wrong_model_or_serial_never_registers(self):
        for name in (b'OTHER&123456789', b'PR30V2&999999999'):
            with self.assertRaises(ValueError):
                self.p.feed(prelude(2, name))
        self.assertEqual(self.models, [])

    def test_conflicting_model_register_rejected_before_publication(self):
        self.p.feed(prelude(2, b'EL30V2&123456789'))
        with self.assertRaises(ValueError):
            self.p.feed(publish(full_reports(1, 'PR30V2')[0]))
        self.assertEqual(self.samples, [])
        self.assertEqual(self.p.publish_count, 0)

    def test_subscription_must_match_serial_and_session(self):
        self.p.feed(prelude(2, b'PR30V2&123456789'))
        for topic in (b'SUB/PR30V2/999999999', b'SUB/EL30V2/123456789'):
            body = bytes([0, 1, 0, len(topic)]) + topic + bytes([0])
            with self.assertRaises(ValueError):
                self.p.feed(packet(0x82, body))
        self.assertEqual(self.models, ['PR30V2'])

    def test_translations_have_all_names_and_matching_placeholders(self):
        base = Path(__file__).resolve().parents[1] / 'custom_components' / 'bluetti_local'
        def shape(obj):
            if isinstance(obj, dict):
                return {key: shape(value) for key, value in obj.items()}
            return sorted(re.findall(r'{[^}]+}', obj))
        source = json.loads((base / 'strings.json').read_text())
        for lang in ('it', 'en', 'uk'):
            translated = json.loads((base / 'translations' / f'{lang}.json').read_text())
            self.assertEqual(shape(source), shape(translated))
            for section in ('config', 'options'):
                text = translated[section]['step']['direct_dns']['description']
                for broker in BROKER_NAMES:
                    self.assertIn(broker, text)
