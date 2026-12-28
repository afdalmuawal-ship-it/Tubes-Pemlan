import os, tempfile
# Test memakai database SQLite sementara, bukan database asli.
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db").replace("\\", "/")
