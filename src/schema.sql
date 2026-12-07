-- Shelfie data model sketch (SQLite)
-- Run with: PRAGMA foreign_keys = ON;  (SQLite doesn't enforce FKs by default)

-- A collection is just a named group, e.g. "Favorite sci-fi", "Road trip playlist".
CREATE TABLE collection (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    description TEXT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- An item is one book, movie, album/song, or game.
-- Items live on their own so the same item can sit in several collections.
CREATE TABLE item (
    id              INTEGER PRIMARY KEY,
    media_type      TEXT NOT NULL CHECK (media_type IN ('book', 'movie', 'music', 'game')),
    title           TEXT NOT NULL,
    creator         TEXT,            -- author / director / artist / developer
    year            INTEGER,
    cover_url       TEXT,
    status          TEXT NOT NULL DEFAULT 'owned'
                    CHECK (status IN ('owned', 'wishlist', 'in_progress', 'completed')),
    rating          INTEGER CHECK (rating BETWEEN 1 AND 10),
    notes           TEXT,

    -- Where the lookup data came from, so you can re-fetch or avoid duplicates.
    external_source TEXT,            -- 'openlibrary', 'tmdb', 'musicbrainz', 'igdb', ...
    external_id     TEXT,            -- ISBN, TMDB id, MusicBrainz MBID, ...

    -- Type-specific extras as JSON, e.g.
    --   book:  {"isbn": "...", "pages": 320, "publisher": "..."}
    --   movie: {"runtime_min": 112}
    --   music: {"track_count": 12}
    --   game:  {"platform": "PC", "location": "Steam"}
    details         TEXT NOT NULL DEFAULT '{}',

    added_at        TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (external_source, external_id)
);

-- Many-to-many link between collections and items.
CREATE TABLE collection_item (
    collection_id INTEGER NOT NULL REFERENCES collection(id) ON DELETE CASCADE,
    item_id       INTEGER NOT NULL REFERENCES item(id)       ON DELETE CASCADE,
    position      INTEGER,           -- optional manual ordering
    added_at      TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (collection_id, item_id)
);

-- Optional: free-form tags (add later if you want them).
CREATE TABLE tag (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE item_tag (
    item_id INTEGER NOT NULL REFERENCES item(id) ON DELETE CASCADE,
    tag_id  INTEGER NOT NULL REFERENCES tag(id)  ON DELETE CASCADE,
    PRIMARY KEY (item_id, tag_id)
);

CREATE INDEX idx_item_media_type ON item(media_type);
CREATE INDEX idx_collection_item_item ON collection_item(item_id);