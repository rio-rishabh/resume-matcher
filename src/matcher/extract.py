PROMPT = """Read the whole job post below and list every technical requirement for the candidate, both must-have and nice-to-have.

What counts as a requirement:
- Programming languages, frameworks, tools, platforms and technical knowledge.
- Years or type of technical experience, and degrees or certifications.

Where to look:
- Required or basic qualifications.
- Preferred qualifications. Never leave these out.
- Sentences elsewhere in the post that say a skill is required, preferred or a plus.

Rules:
- Copy the full requirement word for word, including the years. Do not rephrase, shorten or add anything.
- When requirements are in a list, each list item is one requirement. Do not split it.
- Skip job duties, soft skills, benefits, salary, location and company information.
- Set must_have to false when the post calls it preferred, a plus, a bonus or nice to have. Otherwise set it to true.
- If there are no technical requirements, return an empty list.

Reply only as JSON in this shape:
{"requirements": [{"text": "3+ years of Java", "must_have": true}, {"text": "Experience with Docker", "must_have": false}]}

Job post:
"""
