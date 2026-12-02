import ast, hashlib, json, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def load(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))
def sha(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
A = 'P20_5_7h_20261202T120628321365Z.json'
G = 'P20_5_7g_20261202T120211756393Z.json'
F = 'P20_5_7f_corrected_20261202T115852087433Z.json'

class ArchiveTests(unittest.TestCase):
    def test_manifest(self):
        for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
            h, name = line.split('  ', 1)
            self.assertEqual(sha(name), h, name)
    def test_audit_chain(self):
        a = load(A)
        self.assertEqual(len(a['inputs']), 32)
        for name, h in a['inputs'].items():
            self.assertEqual(sha(name), h, name)
        self.assertEqual(sha('P20_5_7h_final_audit.py'), a['script_sha256'])
    def test_python_syntax(self):
        for p in ROOT.glob('*.py'):
            ast.parse(p.read_text(encoding='utf-8'))
    def test_hflav_bytes(self):
        p = ROOT / 'HFLAV_charm_24532668_verified.json'
        self.assertEqual(hashlib.md5(p.read_bytes()).hexdigest(), 'c14af67c6f332ebd68263732cb81d378')
        self.assertEqual(len(load(p.name)['groups']), 108)
    def test_frozen_points(self):
        a = load(A)
        self.assertEqual(len(a['points']), 9)
        for v in a['points'].values():
            self.assertEqual(len(v['coefficients_GeV_minus2']), 24)
            self.assertEqual(v['H0_coefficient_hash'], v['Hplus_coefficient_hash'])
            self.assertEqual(v['KL_H0_Hplus'], 0)
    def test_corrected_signal(self):
        f = load(F)
        self.assertEqual(f['names'][3], 'BRK_nunu_x1e6_short_distance')
        self.assertEqual(len(f['shared_draws_core']), 1024)
        self.assertEqual(len(f['shared_draws_expanded']), 128)
        for c, e in zip(f['shared_draws_core'], f['shared_draws_expanded']):
            self.assertEqual(c, [x[:3] for x in e])
    def test_toy_counts(self):
        g = load(G)
        self.assertEqual(g['counts']['generated_vectors'], 7000000)
        self.assertEqual(g['counts']['model_scores'], 70000000)
        self.assertEqual(len(g['runs']), 14)
        for r in g['runs']:
            self.assertEqual(len(r['models']), 9)
            self.assertAlmostEqual(r['global_p_SM']['p'], (r['global_p_SM']['count']+1)/(r['N_per_generator']+1))
    def test_environment_patch(self):
        self.assertEqual(sha('environment/flavio-functions.py'), load(A)['environment_patch_sha256'])
    def test_claim_boundary(self):
        a = load(A)
        self.assertEqual(a['scientific_status'], 'PARTIAL')
        self.assertEqual(a['hawking_status'], 'NOT_IDENTIFIABLE_IN_CURRENT_EFT')
        self.assertEqual(len(a['blockers']), 8)
        self.assertEqual(a['recomputed_scores'], 120)

if __name__ == '__main__':
    unittest.main()
