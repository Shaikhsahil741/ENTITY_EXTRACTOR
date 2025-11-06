"""
test_extractions.py
Validates the entity extractor with multiple samples.
"""
import json
from entity_extractor import extract_entities

tests = [
    {
        "sample": 'User: "I\'m working on a React project for my startup TechCo. prefer TypeScript over JavaScript and I\'m based in Mumbai."',
        "expected": {
            "people": [],
            "topics": ["React", "TypeScript", "JavaScript", "Startup"],
            "preferences": [
                {"category": "language", "preference": "TypeScript over JavaScript"}
            ],
            "facts": [
                {"fact": "Works at TechCo", "type": "company"},
                {"fact": "Based in Mumbai", "type": "location"}
            ]
        }
    },
    {
        "sample": 'User: "My name is Sahil Shaikh and I study Computer Science at L.R. Tiwari College in Mira Road."',
        "expected": {
            "people": ["Sahil Shaikh"],
            "topics": ["Computer Science"],
            "preferences": [],
            "facts": [
                {"fact": "Studies Computer Science at L.R. Tiwari College", "type": "education"},
                {"fact": "Located in Mira Road", "type": "location"}
            ]
        }
    },
    
    {
        "sample": 'User: "I\'m learning Python and JavaScript for web development. I like backend work more than frontend."',
        "expected": {
            "people": [],
            "topics": ["Python", "JavaScript", "Web Development"],
            "preferences": [
                {"category": "work type", "preference": "Backend over Frontend"}
            ],
            "facts": []
        }
    },
    {
        "sample": 'User: "Currently Works at Totem as a Developer. I prefer python over golang"',
        "expected": {
            "people": [],
            "topics": ["Works", "Developer"],
            "preferences": [],
            "facts": [
                {"fact": "Works at Totem", "type": "company"},
                {"fact": "Role: Developer", "type": "position"}
            ]
        }
    },
    {
        "sample": 'User: "I love working with Firebase for real-time databases and authentication."',
        "expected": {
            "people": [],
            "topics": ["Firebase", "Databases", "Authentication"],
            "preferences": [
                {"category": "tool", "preference": "Firebase"}
            ],
            "facts": []
        }
    }
]

# Run tests
for i, test in enumerate(tests, 1):
    print(f"\n--- Test {i} ---")
    out = extract_entities(test["sample"])
    print(json.dumps(out, indent=2))

    # Quick comparison
    for key in test["expected"]:
        print(f"{key}: {'OK' if out.get(key) == test['expected'][key] else 'MISMATCH'}")
