CREATE
EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE book
(
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title          TEXT NOT NULL,
    rating         DECIMAL(3, 1) CHECK (rating >= 0.0 AND rating <= 10.0),
    description    TEXT,
    published_year INT CHECK (published_year >= 1450 AND published_year <= 2100),
    created_at     TIMESTAMPTZ      DEFAULT now(),
    updated_at     TIMESTAMPTZ      DEFAULT now()
);


CREATE TABLE genre
(
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name       TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ      DEFAULT now(),
    updated_at TIMESTAMPTZ      DEFAULT now()
);


CREATE TABLE contributor
(
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name  TEXT NOT NULL,
    created_at TIMESTAMPTZ      DEFAULT now(),
    updated_at TIMESTAMPTZ      DEFAULT now()
);

CREATE TABLE book_genre
(
    book_id  UUID NOT NULL REFERENCES book (id) ON DELETE CASCADE,
    genre_id UUID NOT NULL REFERENCES genre (id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, genre_id)
);

CREATE TYPE contributor_role AS ENUM ('author', 'editor', 'illustrator');

CREATE TABLE book_contributor
(
    book_id        UUID             NOT NULL REFERENCES book (id) ON DELETE CASCADE,
    contributor_id UUID             NOT NULL REFERENCES contributor (id) ON DELETE CASCADE,
    role           contributor_role NOT NULL,
    PRIMARY KEY (book_id, contributor_id, role)
);
