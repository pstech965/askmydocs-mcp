# Neon

Neon is a serverless Postgres platform. Its compute can scale to zero when a database is
idle and wake up on the next connection, which saves cost but means the first query
after a pause can be slower.

Neon supports database branching. A branch is a copy-on-write clone of your data, so you
can create a safe staging copy of production in seconds and delete it when you are done.

Every Neon project offers a pooled connection string whose hostname contains the word
pooler. It routes traffic through PgBouncer so that many short-lived clients can share a
small number of Postgres connections.
