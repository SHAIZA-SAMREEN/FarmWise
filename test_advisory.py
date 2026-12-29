from src.advisory.rag_pipeline import get_farmer_advisory


print("=" * 70)
print("AI FARMER ADVISORY SYSTEM")
print("Type 'exit' to stop")
print("=" * 70)


while True:

    query = input("\nFarmer Query: ")

    if query.lower() == "exit":
        break

    result = get_farmer_advisory(query)

    print("\nPredicted Intent:")
    print(result["intent"])

    print(
        "Confidence:",
        round(result["confidence"], 3)
    )

    print("\nAdvisory:")
    print(result["advisory"])

    print("\nRetrieved Source:")
    print(result["source_question"])

    print(
        "\nSimilarity Distance:",
        round(result["source_distance"], 3)
    )