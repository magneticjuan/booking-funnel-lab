WITH quote_stages AS (
    SELECT q.channel,
        MAX(r.id IS NOT NULL) AS booked,
        MAX(p.id IS NOT NULL) AS paid
    FROM quotes AS q
    LEFT JOIN reservations AS r
        ON r.quote_id = q.id
        AND r.confirmed_on BETWEEN q.sent_on AND :as_of
    LEFT JOIN payments AS p
        ON p.reservation_id = r.id
        AND p.status = 'settled'
        AND p.settled_on BETWEEN r.confirmed_on AND :as_of
    WHERE q.sent_on >= :start AND q.sent_on < :end AND q.sent_on <= :as_of
    GROUP BY q.id, q.channel
)
SELECT channel, COUNT(*) AS quoted, SUM(booked) AS booked, SUM(paid) AS paid
FROM quote_stages
GROUP BY channel
ORDER BY quoted DESC, channel;
