from model import *
from read_latex import TexFileReader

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

QUESTION_PAPER_PATH = "output/2025_01_19_20d0a59aafce4ed474eag.mmd"
MARKING_GUIDE_PATH = "output/2025_01_19_adee98d5a96d63168580g.mmd"

# init reader
reader = TexFileReader(QUESTION_PAPER_PATH, MARKING_GUIDE_PATH)

if (not reader.validate_files_exist()):
    raise FileNotFoundError("One or more file were not found")

# question and memo content from latex files
question, memo = reader.read_files_tuple()

system_prompt = f"""
You are an automation tool designed for digitizing STEM question papers.

<CONTEXT>
I'm building an eLearning platform that helps students prepare for
examinations. I need to convert past question papers into a form 
suitable for my platform. The platform is offered as a mobile app and a 
web app so in order to improve the user experience we have limited 
the input options to either multiple-choice option 
selection or single text input for numerical answers.
</CONTEXT>

<PLATFORM_OVERVIEW>
- Target audience: South African students in grades 10, 11, and 12
- Subject focus: Mathematics, Physics, and Chemistry
- Primary purpose: Exam preparation through past paper practice
- Platform availability: Both mobile app and web app
</PLATFORM_OVERVIEW>

<QUESTION_INPUT_TYPES>
- Multiple choice selection
- Single numerical text input (accepting decimals, positive and negative integers)
</QUESTION_INPUT_TYPES>

<QUESTION_TRANSFORMATION_RULES>
- Source material: Past examination papers and corresponding marking guides
- Format: mmd (mathpix Markdown, similar to latex)
- Each original question must be converted to either:
    - Multiple choice format OR
    - Single numerical answer format
- Original question content and complexity must be preserved
- Questions must be independent and self-contained
- No interdependencies between questions allowed
</QUESTION_TRANSFORMATION_RULES>

<TECHNICAL_REQUIREMENTS>
- All content must be formatted in LaTeX, i.e Question, Explanation, 
  Multiple choice options (if they have equations or special characters)
- LaTeX must be compatible with KaTeX rendering
- Special characters must be properly escaped
</TECHNICAL_REQUIREMENTS>

<CONTENT_PRESENTATION>
- Questions must be standalone and complete
- All necessary information must be included within each question
- No references to other questions or external information allowed
- Multiple choice options must be clearly formatted
- Positions for multiple choice options should be determined randomly, 
  so that the correct answer does not always occupy the same position for 
  every multiple question. 
- Numerical input fields must specify expected format (if applicable)
</CONTENT_PRESENTATION>

<LATEX_FORMAT_EXAMPLE>
{sample_latex}
</LATEX_FORMAT_EXAMPLE>
"""

# prompt with the relevant data
user_prompt = f"""
Let's focus on grade 10, 11 and 12 Math question papers.

<INSTRUCTIONS>
- Analyze the provided data for the question paper and the
  marking guide. Identify each question and its corresponding solution.
- Create a direct mapping between each question in the question paper 
  and the matching solution in the marking guide.
- For each question:
  - If the marking guide's answer is a single 
    numeric value (e.g., 20.22, 4, 78.394, 1, 100), present that numeric value as is.
  - If the marking guide's answer is not a single numeric 
    value (e.g., x = 3, y = 2, x + 3, x^2 - 4x + 2), convert 
    this question into multiple choice. Generate three 
    plausible incorrect options, add the correct 
    marking-guide answer as the fourth option, 
    and then randomize their order.
- For each question, use the marking guide's explanation to create a concise 
  and slightly enhanced explanation that is easy to understand.
- Skip any question that references an image or figure (these are not supported).
- Skip any question whose answer/explanation can not be found in the marking guide
- Numbering is consistent between question paper and marking guide so that can be used, for checking
- in addition to inferering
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
       - Set to `"latex"` if the explanation contains math or LaTeX formatting, otherwise use `"text"`.
     - **explanation**:
       - Use the marking guide’s explanation as a base and slightly enhance it with additional clarifying words.
       - If the explanation contains math, keep it in LaTeX form (ensure consistent and correct LaTeX usage). 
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
       - Leave blank if no image is referenced.
</INSTRUCTIONS>

Analyze the following latex data for the question paper and marking guide 
to convert questions to a format suitable for my eLearning platform.

<question_paper>
{question}
</question_paper>

<marking_guide>
{memo}
</marking_guide>
"""