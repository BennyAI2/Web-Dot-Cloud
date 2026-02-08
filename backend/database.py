import aiosqlite
import asyncio

DB_PATH = "lod_cloud.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS nodes (
                url TEXT PRIMARY KEY,
                title TEXT,
                crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS edges (
                source TEXT,
                target TEXT,
                unique_edge TEXT PRIMARY KEY,
                FOREIGN KEY(source) REFERENCES nodes(url),
                FOREIGN KEY(target) REFERENCES nodes(url)
            )
        """)
        await db.commit()
        
        # Migration: Add is_source column if it doesn't exist
        try:
            await db.execute("ALTER TABLE nodes ADD COLUMN is_source BOOLEAN DEFAULT 0")
            await db.commit()
        except Exception:
            pass
            
        # Ensure no NULLs (in case migration failed to set default or old rows)
        await db.execute("UPDATE nodes SET is_source = 0 WHERE is_source IS NULL")
        await db.commit()

async def add_node(url, title=None):
    async with aiosqlite.connect(DB_PATH) as db:
        # Upsert logic: INSERT OR IGNORE, then UPDATE if title is provided
        await db.execute(
            "INSERT OR IGNORE INTO nodes (url, title) VALUES (?, ?)",
            (url, title)
        )
        if title:
            await db.execute("UPDATE nodes SET title = ? WHERE url = ?", (title, url))
        await db.commit()

async def set_source(url):
    print(f"DEBUG: Marking {url} as source")
    async with aiosqlite.connect(DB_PATH) as db:
        # Ensure node exists
        await db.execute("INSERT OR IGNORE INTO nodes (url) VALUES (?)", (url,))
        await db.execute("UPDATE nodes SET is_source = 1 WHERE url = ?", (url,))
        await db.execute("UPDATE nodes SET is_source = 1 WHERE url = ?", (url + "/",)) # Handle potential trailing slash mismatch
        await db.commit()

async def add_edge(source, target):
    unique_edge = f"{source}->{target}"
    async with aiosqlite.connect(DB_PATH) as db:
        # Ensure target node exists slightly, though we usually add nodes first
        await db.execute(
            "INSERT OR IGNORE INTO nodes (url) VALUES (?)",
            (target,)
        )
        await db.execute(
            "INSERT OR IGNORE INTO edges (source, target, unique_edge) VALUES (?, ?, ?)",
            (source, target, unique_edge)
        )
        await db.commit()

async def get_graph_data():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT url, title, is_source FROM nodes") as cursor:
            nodes = [dict(row) for row in await cursor.fetchall()]
        
        async with db.execute("SELECT source, target FROM edges") as cursor:
            edges = [dict(row) for row in await cursor.fetchall()]

        if nodes:
            print(f"DEBUG: First node keys: {nodes[0].keys()}")
            
    return {"nodes": [{"id": n["url"], "title": n["title"] or n["url"], "is_source": bool(n["is_source"])} for n in nodes], "links": edges}

async def clear_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM edges")
        await db.execute("DELETE FROM nodes")
        await db.commit()
