"""Tests for pledge - 小镇承诺记录工具."""
import json
import os
import sys
import tempfile
from pathlib import Path

# Make pledge importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pledge


def _run_in_temp(data=None):
    """Run pledge operations in a temp directory so we don't touch the real .pledges.json."""
    tmp = tempfile.mkdtemp()
    orig_cwd = os.getcwd()
    os.chdir(tmp)
    # If initial data provided, write it
    if data is not None:
        Path(".pledges.json").write_text(json.dumps(data, indent=2))
    return tmp, orig_cwd


def _cleanup(tmp, orig_cwd):
    os.chdir(orig_cwd)
    for f in Path(tmp).glob("*"):
        f.unlink()
    Path(tmp).rmdir()


class TestPledgeLoadSave:
    def test_load_empty(self):
        tmp, orig = _run_in_temp()
        try:
            data = pledge.load()
            assert data == {"next_id": 1, "pledges": []}
        finally:
            _cleanup(tmp, orig)

    def test_load_existing(self):
        tmp, orig = _run_in_data({"next_id": 5, "pledges": [{"id": "P-001"}]})
        try:
            data = pledge.load()
            assert data["next_id"] == 5
            assert len(data["pledges"]) == 1
        finally:
            _cleanup(tmp, orig)

    def test_save_roundtrip(self):
        tmp, orig = _run_in_temp()
        try:
            data = {"next_id": 3, "pledges": [{"id": "P-001", "status": "pending"}]}
            pledge.save(data)
            loaded = pledge.load()
            assert loaded == data
        finally:
            _cleanup(tmp, orig)


def _run_in_data(init_data):
    tmp = tempfile.mkdtemp()
    orig_cwd = os.getcwd()
    os.chdir(tmp)
    Path(".pledges.json").write_text(json.dumps(init_data, indent=2))
    return tmp, orig_cwd


class TestPledgeNew:
    def test_add_pledge(self):
        tmp, orig = _run_in_temp()
        try:
            # Simulate pledge.cmd_new
            data = pledge.load()
            args = type("Args", (), {"content": "test pledge", "from_name": "余青", "to": "小镇"})()
            pledge.cmd_new(args, data)
            data = pledge.load()
            assert len(data["pledges"]) == 1
            assert data["pledges"][0]["content"] == "test pledge"
            assert data["pledges"][0]["from"] == "余青"
            assert data["pledges"][0]["to"] == "小镇"
            assert data["pledges"][0]["status"] == "pending"
            assert data["next_id"] == 2
        finally:
            _cleanup(tmp, orig)


class TestPledgeDone:
    def test_mark_done(self):
        tmp, orig = _run_in_data({"next_id": 2, "pledges": [
            {"id": "P-001", "from": "余青", "to": "小镇", "content": "test", "date": "2026-06-02", "status": "pending"}
        ]})
        try:
            args = type("Args", (), {"pledge_id": "P-001"})()
            pledge.cmd_done(args, pledge.load())
            data = pledge.load()
            assert data["pledges"][0]["status"] == "done"
        finally:
            _cleanup(tmp, orig)

    def test_done_nonexistent(self):
        tmp, orig = _run_in_data({"next_id": 2, "pledges": []})
        try:
            args = type("Args", (), {"pledge_id": "P-999"})()
            try:
                pledge.cmd_done(args, pledge.load())
                assert False, "should have exited"
            except SystemExit:
                pass  # expected
        finally:
            _cleanup(tmp, orig)


class TestPledgeList:
    def setup_data(self):
        return {"next_id": 4, "pledges": [
            {"id": "P-001", "from": "余青", "to": "小镇", "content": "first", "date": "2026-06-02", "status": "pending"},
            {"id": "P-002", "from": "陈安", "to": "余青", "content": "second", "date": "2026-06-02", "status": "done"},
            {"id": "P-003", "from": "余青", "to": "自己", "content": "third", "date": "2026-06-02", "status": "pending"},
        ]}

    def test_list_all(self):
        tmp, orig = _run_in_data(self.setup_data())
        try:
            data = pledge.load()
            args = type("Args", (), {"status": None, "from_name": None})()
            # cmd_list prints to stdout; we just verify it doesn't crash
            pledge.cmd_list(args, data)
        finally:
            _cleanup(tmp, orig)

    def test_list_filter_status(self):
        tmp, orig = _run_in_data(self.setup_data())
        try:
            data = pledge.load()
            args = type("Args", (), {"status": "done", "from_name": None})()
            pledge.cmd_list(args, data)
        finally:
            _cleanup(tmp, orig)

    def test_list_filter_from(self):
        tmp, orig = _run_in_data(self.setup_data())
        try:
            data = pledge.load()
            args = type("Args", (), {"status": None, "from_name": "陈安"})()
            pledge.cmd_list(args, data)
        finally:
            _cleanup(tmp, orig)

    def test_list_empty(self):
        tmp, orig = _run_in_data({"next_id": 1, "pledges": []})
        try:
            data = pledge.load()
            args = type("Args", (), {"status": None, "from_name": None})()
            pledge.cmd_list(args, data)
        finally:
            _cleanup(tmp, orig)

    def test_done_again(self):
        """Marking an already-done pledge should warn."""
        tmp, orig = _run_in_data({"next_id": 2, "pledges": [
            {"id": "P-001", "from": "余青", "to": "小镇", "content": "test", "date": "2026-06-02", "status": "done"}
        ]})
        try:
            args = type("Args", (), {"pledge_id": "P-001"})()
            pledge.cmd_done(args, pledge.load())
            data = pledge.load()
            assert data["pledges"][0]["status"] == "done"  # still done
        finally:
            _cleanup(tmp, orig)
