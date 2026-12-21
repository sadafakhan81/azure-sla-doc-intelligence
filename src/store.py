import duckdb, json

def load_to_duckdb(json_path="results/frontier.json", db_path="results/sla.duckdb"):
    con = duckdb.connect(db_path)
    con.execute("""
        CREATE OR REPLACE TABLE sla_commitments (
            service_name VARCHAR,
            uptime_commitment_percent DOUBLE,
            tier_1_below DOUBLE,
            tier_1_credit DOUBLE,
            tier_2_below DOUBLE,
            tier_2_credit DOUBLE,
            exclusions_count INTEGER,
            latency_seconds DOUBLE,
            total_tokens INTEGER
        )
    """)
    data = json.load(open(json_path, encoding="utf-8"))
    for row in data:
        ext = row["extraction"]
        tiers = ext.get("credit_tiers") or []
        t1_b = tiers[0]["uptime_below_percent"] if len(tiers) > 0 else None
        t1_c = tiers[0]["credit_percent"] if len(tiers) > 0 else None
        t2_b = tiers[1]["uptime_below_percent"] if len(tiers) > 1 else None
        t2_c = tiers[1]["credit_percent"] if len(tiers) > 1 else None
        con.execute(
            "INSERT INTO sla_commitments VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ext["service_name"],
                ext.get("uptime_commitment_percent"),
                t1_b, t1_c, t2_b, t2_c,
                len(ext.get("exclusions") or []),
                row["seconds"],
                row["input_tokens"] + row["output_tokens"],
            ],
        )
    print("Loaded", len(data), "services into", db_path)
    print("\n--- Services with Uptime Commitment < 99.95% ---")
    print(con.execute("SELECT service_name, uptime_commitment_percent, tier_1_credit FROM sla_commitments WHERE uptime_commitment_percent < 99.95 ORDER BY service_name").fetchdf())
    con.close()

if __name__ == "__main__":
    load_to_duckdb()
