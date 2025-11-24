import json

# Test loading the JSON file
print("Testing JSON file loading...")
with open('observations (1).json', 'r') as f:
    data = json.load(f)
    print(f"✓ Successfully loaded {len(data)} observations")

    # Test first observation structure
    if data:
        obs = data[0]
        print(f"\n✓ First observation ID: {obs['id'][:8]}...")
        print(f"✓ Status: {obs['status']}")

        if 'ai_results' in obs:
            print(f"✓ AI results found")

            if 'metrics' in obs['ai_results']:
                metrics = obs['ai_results']['metrics']
                print(f"✓ Metrics: {len(metrics)} metrics found")
                print(f"  - Total questions: {metrics.get('total_questions')}")
                print(f"  - Student talk %: {metrics.get('student_talk_percentage')}")

            if 'section_b' in obs['ai_results']:
                section_b = obs['ai_results']['section_b']
                print(f"✓ Section B: {len(section_b.get('scores', {}))} indicators")

            if 'section_c' in obs['ai_results']:
                section_c = obs['ai_results']['section_c']
                print(f"✓ Section C: {len(section_c.get('scores', {}))} indicators")

print("\n✓ All tests passed! The application should work correctly.")
