"""Offline synthetic tests; no real home, no network, no Codex execution."""
import argparse
import contextlib
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'installer'))
from agentlean import Installer, Refusal, atomic, marker

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home=Path(self.temp.name)/'home'
        self.home.mkdir()
        self.i=Installer(self.home,Path(__file__).resolve().parents[1])
        self.log=contextlib.redirect_stdout(io.StringIO())
        self.log.__enter__()
        self.addCleanup(self.log.__exit__,None,None,None)
    def args(self,*components, validated=(), luna=None, sol=None):
        return argparse.Namespace(components=components,validated=validated,luna_model=luna,sol_model=sol)
    def create(self,rel,data=b'original\n',mode=0o600):
        p=self.home/rel
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data);p.chmod(mode)
        return p
    def test_dry_run_no_writes(self):
        self.i.install(self.args('core','context'))
        self.assertEqual(list(self.home.iterdir()),[])
    def test_exact_restore_and_mode(self):
        p=self.create('.codex/AGENTS.md',b'original\r\n',0o640)
        self.i.install(self.args('core'),True)
        self.assertIn(marker('core'),p.read_bytes())
        self.assertEqual(p.stat().st_mode&0o777,0o640)
        self.i.rollback('core',True)
        self.assertEqual(p.read_bytes(),b'original\r\n')
        self.assertEqual(p.stat().st_mode&0o777,0o640)
    def test_component_rollback_preserves_other_blocks_and_edits(self):
        p=self.create('.codex/AGENTS.md',b'private\n')
        self.i.install(self.args('core','context'),True)
        p.write_bytes(p.read_bytes()+b'User later addition\n')
        self.i.rollback('core',True)
        self.assertNotIn(marker('core'),p.read_bytes())
        self.assertIn(marker('context'),p.read_bytes())
        self.i.rollback('context',True)
        self.assertEqual(p.read_bytes(),b'private\nUser later addition\n')
    def test_new_policy_file_removed_on_rollback(self):
        self.i.install(self.args('core'),True)
        self.i.rollback('core',True)
        self.assertFalse((self.home/'.codex/AGENTS.md').exists())
    def test_modified_block_refusal(self):
        self.i.install(self.args('core'),True)
        p=self.home/'.codex/AGENTS.md';p.write_bytes(p.read_bytes().replace(b'Core execution',b'Changed execution'))
        old=p.read_bytes()
        with self.assertRaises(Refusal): self.i.rollback('core',True)
        self.assertEqual(p.read_bytes(),old)
    def test_conflicting_agent_file_preflight(self):
        p=self.create('.codex/agents/luna_worker.toml',b'other definition')
        with self.assertRaises(Refusal):
            self.i.install(self.args('core','routing',validated=['routing'],luna='model-a',sol='model-b'),True)
        self.assertEqual(p.read_bytes(),b'other definition')
        self.assertFalse((self.home/'.codex/AGENTS.md').exists())
    def test_routing_explicit_models_and_rollback(self):
        import tomllib
        self.i.install(self.args('routing',validated=['routing'],luna='model-a',sol='model-b'),True)
        p=self.home/'.codex/agents/sol_advisor.toml'
        self.assertEqual(tomllib.loads(p.read_text())['model'],'model-b')
        self.assertEqual(tomllib.loads(p.read_text())['sandbox_mode'],'read-only')
        self.assertFalse((self.home/'.codex/config.toml').exists())
        self.i.rollback('routing',True)
        self.assertFalse(p.exists())
    def test_identical_agent_not_owned(self):
        path='configurations/templates/agents/luna_worker.toml.example'
        body=self.i.source(path).replace(b'# model = "SELECT_A_SUPPORTED_MODEL"',b'model = "model-a"')
        p=self.create('.codex/agents/luna_worker.toml',body)
        self.i.install(self.args('routing',validated=['routing'],luna='model-a',sol='model-b'),True)
        self.i.rollback('routing',True)
        self.assertEqual(p.read_bytes(),body)
    def test_missing_validation_dependency_and_upstream(self):
        for a in [self.args('handoff'),self.args('hibernation',validated=['hibernation']),self.args('quota-controller')]:
            with self.assertRaises(Refusal): self.i.install(a)
        self.assertEqual(list(self.home.iterdir()),[])
    def test_symlink_and_hardlink_refusal(self):
        outside=Path(self.temp.name)/'outside';outside.mkdir()
        (self.home/'.codex').symlink_to(outside,target_is_directory=True)
        with self.assertRaises(Refusal):self.i.install(self.args('core'))
        (self.home/'.codex').unlink();(self.home/'.codex').mkdir()
        original=outside/'original';original.write_bytes(b'safe')
        os.link(original,self.home/'.codex/AGENTS.md')
        with self.assertRaises(Refusal):self.i.install(self.args('core'))
        self.assertEqual(original.read_bytes(),b'safe')
    def test_pending_journal_recovery(self):
        # Simulate a failure after the first of three routing writes.
        original_atomic=atomic
        def fail(path,data,mode):
            if path.name=='sol_advisor.toml': raise OSError('simulated interruption')
            return original_atomic(path,data,mode)
        with patch('agentlean.atomic',side_effect=fail):
            with self.assertRaises(OSError):self.i.install(self.args('routing',validated=['routing'],luna='model-a',sol='model-b'),True)
        self.assertEqual(self.i.manifests()['routing'][1]['state'],'pending')
        with self.assertRaises(Refusal):self.i.install(self.args('core'))
        self.i.rollback('routing',True)
        self.assertFalse((self.home/'.codex/agents/luna_worker.toml').exists())
        self.assertFalse(self.i.manifests())
    def test_private_backup_and_dry_rollback(self):
        p=self.create('.codex/AGENTS.md',b'private\n')
        self.i.install(self.args('core'),True)
        folder,_=self.i.manifests()['core']
        self.assertEqual(folder.stat().st_mode&0o777,0o700)
        for item in folder.iterdir(): self.assertEqual(item.stat().st_mode&0o777,0o600)
        prior=p.read_bytes();self.i.rollback('core');self.assertEqual(p.read_bytes(),prior)
    def test_controller_binary_exact_and_unmanaged(self):
        # Mock external prerequisites only; actual shipped bytes/hash exercised.
        with patch.object(self.i,'pinned'),patch.object(self.i,'executable'):
            self.i.install(self.args('quota-controller'),True)
            p=self.home/'.local/bin/codex-quota-check'
            self.assertTrue(os.access(p,os.X_OK))
            self.i.install(self.args('quota-policy',validated=['quota-policy']),True)
            with self.assertRaises(Refusal):self.i.rollback('quota-controller',True)
            self.i.rollback('quota-policy',True);self.i.rollback('quota-controller',True)
            self.assertFalse(p.exists())
    def test_existing_controller_not_deleted(self):
        body=self.i.source('integrations/quota-controller/codex-quota-check')
        p=self.create('.local/bin/codex-quota-check',body,0o755)
        with patch.object(self.i,'pinned'),patch.object(self.i,'executable'):
            self.i.install(self.args('quota-controller'),True)
            self.i.rollback('quota-controller',True)
        self.assertEqual(p.read_bytes(),body)
    def test_live_agent_configuration_untouched(self):
        cfg=self.create('.codex/config.toml',b'model = "existing"\n')
        hooks=self.create('.codex/hooks.json',b'{"hooks":{}}\n')
        self.i.install(self.args('core','context'),True)
        self.assertEqual(cfg.read_bytes(),b'model = "existing"\n')
        self.assertEqual(hooks.read_bytes(),b'{"hooks":{}}\n')

if __name__=='__main__': unittest.main()
