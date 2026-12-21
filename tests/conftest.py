import shutil
from pathlib import Path

import pytest
from pybatfish.client.session import Session

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def bf(tmp_path_factory):

    snapshot_dir = tmp_path_factory.mktemp("snapshot")
    shutil.copytree(REPO_ROOT / "configs", snapshot_dir / "configs")

    session = Session(host="localhost")
    session.set_network("nimbus")
    session.init_snapshot(str(snapshot_dir), name="baseline", overwrite=True)

    print(session.q.initIssues().answer().frame())
    return session

