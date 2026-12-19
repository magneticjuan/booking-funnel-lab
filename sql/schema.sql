CREATE TABLE quotes (
    id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL,
    sent_on TEXT NOT NULL
);

CREATE TABLE reservations (
    id INTEGER PRIMARY KEY,
    quote_id INTEGER NOT NULL REFERENCES quotes(id),
    confirmed_on TEXT NOT NULL
);

CREATE TABLE payments (
    id INTEGER PRIMARY KEY,
    reservation_id INTEGER NOT NULL REFERENCES reservations(id),
    settled_on TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('settled', 'failed'))
);

CREATE INDEX quotes_sent_on ON quotes(sent_on);
CREATE INDEX reservations_quote_id ON reservations(quote_id);
CREATE INDEX payments_reservation_id ON payments(reservation_id);
