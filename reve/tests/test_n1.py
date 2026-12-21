import unittest

from reve.lab import n1


class PinChecks(unittest.TestCase):
    def test_added_input_and_rerouted_gate(self):
        labels = {('U7','ENABLE'),('U3','PC14-OSC32_IN')}
        ok = {('U3','3'),('U7','31')}
        n1.independent('MOTOR_ENABLE', labels, ok)
        for bad in (ok|{('J1','1')}, {('U3','3'),('U7','33')}, {('U3','3')}):
            with self.assertRaisesRegex(ValueError, 'contacts'):
                n1.independent('MOTOR_ENABLE', labels, bad)
        with self.assertRaisesRegex(ValueError, 'labels'):
            n1.independent('MOTOR_ENABLE', {('U7','INHA'),('U3','PC14-OSC32_IN')},ok)

    def test_declaration_and_duplicate_contact(self):
        with self.assertRaises(ValueError):
            n1.xml(b'<!DOCTYPE eagle [<!ENTITY x "do not load">]><eagle/>')
        tree = n1.xml(b'<eagle><signals><signal name="a"><contactref element="r" pad="1"/>'
                      b'</signal><signal name="b"><contactref element="r" pad="1"/>'
                      b'</signal></signals></eagle>')
        with self.assertRaisesRegex(ValueError,'twice'):
            n1.physical(tree)

    @unittest.skipUnless((n1.LOC/'moteus-tree.json').exists() and n1.FOLDER.exists(),
                         'no public source cache')
    def test_received_board_adding_an_external_pad_changes_conclusion(self):
        index = n1.tree()
        s = n1.xml(n1.raw_source('moteus_n1.sch',index))
        b = n1.xml(n1.raw_source('moteus_n1.brd',index))
        self.assertEqual(n1.audit(s,b)[0]['contacts'], 617)
        n1.XML.SubElement(b.find('.//signal[@name="MOTOR_HIZ"]'), 'contactref',
                          element='extra_header', pad='1')
        with self.assertRaisesRegex(ValueError,'differ'):
            n1.audit(s,b)
