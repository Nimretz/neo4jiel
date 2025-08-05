import sys
import csv
from neo4j import GraphDatabase

if len(sys.argv) != 2:
    print("Usage: python ACLME.py <usernames_file>")
    sys.exit(1)
#use SAMACCOUNTNAME
usernames_file = sys.argv[1]
output_file = "acl_results.csv"

# Neo4j credentials
uri = "bolt://localhost:7687"
user = "neo4j"
password = "bloodhoundcommunityedition"

driver = GraphDatabase.driver(uri, auth=(user, password))
#return users' ACL on Group/object
query = """
MATCH (u:User)
WHERE toLower(u.samaccountname) = toLower($sam)
MATCH (u)-[r1]->(n)
WHERE r1.isacl = true
RETURN u.name AS UserName, type(r1) as ACL, n.name as ToGroup, n.description AS GroupDescription
"""

def run_query(session, samaccountname):
    return session.run(query, sam=samaccountname).data()

with open(usernames_file, "r") as f:
    usernames = [line.strip() for line in f if line.strip()]

with open(output_file, mode='w', newline='', encoding='utf-8') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=["UserName", "ACL", "ToGroup", "GroupDescription"])
    writer.writeheader()

    with driver.session() as session:
        for sam in usernames:
            results = run_query(session, sam)
            if not results:
                print(f"[!] No ACL entries found for: {sam}")
            for row in results:
                # Print to console
                print(f"[+] {row['UserName']} -> {row['ACL']} -> {row['ToGroup']} | {row.get('GroupDescription', '')}")
                # Write to CSV
                writer.writerow({
                    "UserName": row["UserName"],
                    "ACL": row["ACL"],
                    "ToGroup": row["ToGroup"],
                    "GroupDescription": row.get("GroupDescription", "")
                })

print(f"\n[+] All results saved to: {output_file}")
