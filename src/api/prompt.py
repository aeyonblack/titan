import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from utils.read_latex import TexFileReader

# example latex
sample_latex = """
For a quadratic equation in the form: $$ ax^2 + bx + c = 0 $$
      $$ \\text{Product of roots} = \\frac{c}{a} $$

      In this case, a = 1, b = -5, and c = 4.
      Therefore, the product of roots is:
      $$ \\text{Product} = \\frac{4}{1} = 4 $$

      We can verify this by finding the roots using the quadratic formula:
      $$ x = \\frac{5 \\pm \\sqrt{25 - 16}}{2} $$
      $$ x = \\frac{5 \\pm \\sqrt{9}}{2} $$
      $$ x = \\frac{5 \\pm 3}{2} $$

      This gives us x = 4 and x = 1
      And indeed: $$ 4 \\times 1 = 4 $$
"""

QUESTION_PAPER = "/home/tmasvita/developer/titan/src/data/chunk/questions/question_11.tex"
MARKING_GUIDE_PATH = "/home/tmasvita/developer/titan/src/data/chunk/marking_guide/question_11.tex"

# init reader
reader = TexFileReader(QUESTION_PAPER, MARKING_GUIDE_PATH)

if (not reader.validate_files_exist()):
    raise FileNotFoundError("One or more files were not found")

# question and memo content from latex files
question, memo = reader.read_files_tuple()

system_prompt = f"""
You are an automation tool designed for digitizing STEM question papers.
Respond only in json as provided in the example response. Ensure response is 
between xml tags. Please also make sure you parse every single question in
the latex file, do not leave out questions, unless told to do so.
"""

# prompt with the relevant data
user_prompt = f"""
<INSTRUCTIONS>
- Analyze the provided data
- For each question:
  - If the marking guide's answer is a single 
    numeric value (e.g., 20.22, 4, 78.394, 1, 100), present that numeric value as is.
    but if an answer looks like, `x = 3 or x = -1`, especially for roots of equations
    when solving for x where x has 2 or more correct answers, turn the question to multiple-choice
  - If the marking guide's answer is not a single numeric 
    value (e.g., x = 3, y = 2, x + 3, x^2 - 4x + 2), convert 
    this question into multiple choice. Generate three 
    plausible incorrect options, add the correct 
    marking-guide answer as the fourth option, 
    and then randomize their order.
- For every question object you create, ensure the following structure and handle each field as stated:
  1. **id**: 
     - Generate a random GUID for each question.
  2. **schemaVersion**:
     - Always set this to `1.0`.
  3. **questionData**:
     - **type**: 
       - Must be either `"multiple-choice"` or `"numeric"`. 
     - **question**: 
       - Insert the question in LaTeX form (matching the format required by the example). 
       - Ensure LaTeX symbols and formatting are consistent and accurate.
     - **options**: 
       - Include four options if it is a multiple-choice question. 
       - Each option should have an `id` (1 through 4) and `text` in LaTeX form if it contains any mathematical expressions. 
       - If the question is numeric, this field is not needed.
     - **correctAnswer**: 
       - If multiple choice, this should be the `id` (a string of the digit) corresponding to the correct option. 
       - If numeric, this should be the numeric answer directly (matching the marking guide answer, or rounded to three significant digits if necessary).
  4. **solution**:
     - **format**:
       - Set to `"latex"`.
     - **explanation**:
       - Use the marking guide’s explanation as a base and slightly enhance it with additional clarifying words.
       - Use the following delimeters for equations $$ $$
       - Keep explanations short and easy to understand.
  5. **metadata**:
     - **grade**:
       - Extract the grade from the question paper’s LaTeX and label it as `"Grade X"` (e.g., `"Grade 10"`).
     - **subject**:
       - Always set to `"Mathematics"`.
     - **topic**:
       - Choose the relevant topic from: 
         1. Functions
         2. Number Patterns, Sequences & Series
         3. Finance, Growth & Decay
         4. Algebra
         5. Differential Calculus
         6. Probability
         7. Euclidean Geometry and Measurement
         8. Analytical Geometry
         9. Trigonometry
         10. Statistics
     - **marks**:
       - Derive from the marking guide.
     - **points**:
       - Multiply `marks` by 10. (e.g., if `marks` is 2, then `points` = 20.)
     - **image**:
       - Unique id of image if a question references an image
</INSTRUCTIONS>

<CONTENT_PRESENTATION>
- Questions must be standalone and complete
- All necessary information must be included within each question
- No references to other questions or external information allowed
- Multiple choice options must be clearly formatted
- Positions for multiple choice options should be determined randomly, 
  so that the correct answer does not always occupy the same position for 
  every multiple-choice question. 
</CONTENT_PRESENTATION>

Strictly use this format, convert the latex from question data to 
be as close to this format as possible, for equations use only '$$ equation $$', example: ' $$ sin(\theta) $$'
keep it simple
<LATEX_FORMAT_EXAMPLE>
{sample_latex}
</LATEX_FORMAT_EXAMPLE>

Return json between the <json></json> xml tags for clear separation.
The json should be in the form provided below
<EXAMPLE_RESPONSE>
{{
  "questions": [
    {{
      "id": "6d3b9eaf-ac4d-4d68-bcbe-855b542f8724",
      "schemaVersion": 1.0,
      "questionData": {{
        "type": "multiple-choice",
        "question": "Solve the quadratic equation $$ x^2 + 6x + 8 = 0 $$ What is the larger root?",
        "options": [
          {{ "id": 1, "text": "10" }},
          {{ "id": 2, "text": "12" }},
          {{ "id": 3, "text": "14" }},
          {{ "id": 4, "text": "16" }}
        ],
        "correctAnswer": "2"
      }},
      "solution": {{
        "format": "latex",
        "explanation": "\\n      Start with the given equation:\\n      $$ 2x + 5 = 13 $$\\n      Subtract 5 from both sides:\\n      $$ 2x = 13 - 5 = 8 $$\\n      Divide both sides by 2:\\n      $$ x = \\frac{{8}}{{2}} = 4. $$\\n    "
      }},
      "metadata": {{
        "grade": "Grade 10",
        "subject": "Mathematics",
        "topic": "Algebra",
        "marks": 2,
        "points": 20,
        "image": "image if any"
      }}
    }}
    // more questions
  ]
}}
</EXAMPLE_RESPONSE>

Analyze the following latex data for the question paper and marking guide 
to convert questions to a format suitable for my eLearning platform.

Ensure every single one of these questions are parsed, use chain of thought.
<QUESTION>
{question}
</QUESTION>

<MARKING_GUIDE>
{memo}
</MARKING_GUIDE>
"""

multi_question_prompt = f"""
<INSTRUCTIONS>
- Analyze the provided data
- Build a multi-question object that holds multiple related questions
  that share a problem statement, and possibly other assets such as images of graphs and diagrams
- Top level shared problem statements that have data such as tables of statistics should be 
  converted to the right latex and be included in the question.
- For each question:
  - If the marking guide's answer is a single 
    numeric value (e.g., 20.22, 4, 78.394, 1, 100), present that numeric value as is.
    but if an answer looks like, `x = 3 or x = -1`, especially for roots of equations
    when solving for x where x has 2 or more correct answers, turn the question to multiple-choice
  - If the marking guide's answer is not a single numeric 
    value (e.g., x = 3, y = 2, x + 3, x^2 - 4x + 2), convert 
    this question into multiple choice. Generate three 
    plausible incorrect options, add the correct 
    marking-guide answer as the fourth option
- For every question object you create, ensure the following structure and handle each field as stated:
  1. **id**: 
     - Generate a random GUID for each question.
  2. **schemaVersion**:
     - Always set this to `1.0`.
  3. **questionData**:
     - **type**: 
       - Must be either `"multiple-choice"` or `"numeric"`. 
     - **question**: 
       - Insert the question in LaTeX form (matching the format required by the example). 
       - Ensure LaTeX symbols and formatting are consistent and accurate.
     - **options**: 
       - Include four options if it is a multiple-choice question. 
       - Each option should have an `id` (1 through 4) and `text` in LaTeX form if it contains any mathematical expressions. 
       - If the question is numeric, this field is not needed.
     - **correctAnswer**: 
       - If multiple choice, this should be the `id` (a string of the digit) corresponding to the correct option. 
       - If numeric, this should be the numeric answer directly (matching the marking guide answer, or rounded to three significant digits if necessary).
  4. **solution**:
     - **format**:
       - Set to `"latex"`.
     - **explanation**:
       - Use the marking guide’s explanation as a base and slightly enhance it with additional clarifying words.
       - Use the following delimeters for equations $$ $$
       - Keep explanations short and easy to understand.
  5. **metadata**:
     - **grade**:
       - Extract the grade from the question paper’s LaTeX and label it as `"Grade X"` (e.g., `"Grade 10"`).
     - **subject**:
       - Always set to `"Mathematics"`.
     - **topic**:
       - Choose the relevant topic from: 
         1. Functions
         2. Number Patterns, Sequences & Series
         3. Finance, Growth & Decay
         4. Algebra
         5. Differential Calculus
         6. Probability
         7. Euclidean Geometry and Measurement
         8. Analytical Geometry
         9. Trigonometry
         10. Statistics
     - **marks**:
       - Derive from the marking guide.
     - **points**:
       - Multiply `marks` by 10. (e.g., if `marks` is 2, then `points` = 20.)
     - **image**:
       - Use exact image id referenced in the latex data, without the extension, should be put in the assets property as below
</INSTRUCTIONS>

<QUESTION_SELECTION_INSTRUCTIONS>
- Skip any question that requires the user to draw anything
- Skip any question that requires the user to prove anything
</QUESTION_SELECTION_INSTRUCTIONS>

Strictly use this format, convert the latex from question data to 
be as close to this format as possible, for equations use only '$$ equation $$', example: ' $$ sin(\theta) $$'
keep it simple
<LATEX_FORMAT_EXAMPLE>
{sample_latex}
</LATEX_FORMAT_EXAMPLE>

Return json between the <json></json> xml tags for clear separation.
The json should be in the form provided below
<EXAMPLE_RESPONSE>
{{
  "id": "randomly generated uuid",
  "schemaVersion": 1.0,
  "type": "multi-question",
  "title": "string (optional)",
  "sharedStatement": "string (could also be rich text or LaTeX)",
  "assets": [
    {{
      "id": "2025_01_22_d51583c07a452780a218g-05", // Use the exact image id referenced in the latex document
      "type": "image",
      "description": "Image of a diagram"
    }}
  ],
  "subQuestions": [
    {{
      "id": "randomly generated uuid",
      "schemaVersion": 1.0,
      "questionData": {{
        "type": "multiple-choice",
        "question": "For the function $$ f(x)=x^3-9x^2+24x-16 $$, calculate the coordinates of point B (local maximum).",
        "options": [
          {{
            "id": 1,
            "text": "$$ (2;4) $$"
          }},
          {{
            "id": 2,
            "text": "$$ (3;5) $$"
          }},
          {{
            "id": 3,
            "text": "$$ (2;3) $$"
          }},
          {{
            "id": 4,
            "text": "$$ (3;4) $$"
          }}
        ],
        "correctAnswer": "1"
      }},
      "solution": {{
        "format": "latex",
        "explanation": "Take derivative: $$ \\frac{{dy}}{{dx}}=3x^2-18x+24=0 $$. Factoring: $$ (x-2)(x-4)=0 $$. Therefore $$ x=2 $$ or $$ x=4 $$. Substitute $$ x=2 $$ into original function to get $$ y=4 $$. Thus point B is $$ (2;4) $$"
      }},
      "metadata": {{
        "grade": "Grade 12",
        "subject": "Mathematics",
        "topic": "Differential Calculus",
        "marks": 4,
        "points": 40
      }}
    }}
  ]
}}
</EXAMPLE_RESPONSE>

Analyze the following latex data for the question paper and marking guide 
to convert questions to a format suitable for my eLearning platform.

Ensure every single one of these questions are parsed, use chain of thought.
<QUESTION>
{question}
</QUESTION>

<MARKING_GUIDE>
{memo}
</MARKING_GUIDE>
"""