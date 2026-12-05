import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from eaops.tools_page import render_tools
from eaops.core import RepositoryModel

class ToolsPageTest(unittest.TestCase):
    def test_converter_build_and_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"index.html").write_text('<div class="nav-title">Repository</div>')
            repo=RepositoryModel(root,{})
            repo.metamodel={"elementTypes":{"ApplicationComponent":{}},"relationshipTypes":{"Association":{}},
                            "relationshipMatrix":{"gitBlobSha":"fixture"},"standard":"ArchiMate 3.2"}
            with patch("eaops.tools_page.load_repository",return_value=repo),patch("eaops.tools_page.load_relationship_matrix",return_value=("3.2",{("ApplicationComponent","ApplicationComponent"):frozenset({"Association"})})):
                render_tools(root,root/"tools.html")
                render_tools(root,root/"tools.html")
            page=(root/"tools.html").read_text()
            self.assertIn("Data conversion &amp; reports",page)
            self.assertIn("connect-src 'none'",page)
            payload=json.loads(page.split('<script id="profile" type="application/json">')[1].split("</script>")[0])
            self.assertEqual(payload["matrix"]["ApplicationComponent|ApplicationComponent"],["Association"])
            self.assertEqual((root/"index.html").read_text().count('href="tools.html"'),1)
