from model import *
from read_latex import TexFileReader

# exmaple question
sample_question = Question(
        question_data=QuestionData(
            type=QuestionType.MULTIPLE_CHOICE,
            question="Solve the quadratic equation $$ x^2 + 6x + 8 = 0 $$ What is the larger root?",
            options=[
                Option(1, "10"),
                Option(2, "12"),
                Option(3, "14"),
                Option(4, "16")
            ],
            correct_answer="2"
        ),
        solution=Solution(
            explanation="\\n      Start with the equation:\\n      $$ x^2 + 6x + 8 = 0 $$\\n      Factor the equation:\\n      $$ (x + 2)(x + 4) = 0 $$\\n      Solve for x:\\n      $$ x = -2 \\text{ or } x = -4 $$\\n      The larger root is -2.\\n    "
        ),
        metadata=Metadata(
            grade="Grade 10",
            subject="Mathematics",
            topic=TopicType.ALGEBRA,
            marks=2
        )
    )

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

# init reader
reader = TexFileReader("latex/question/2025_01_18_ec019c9316885985d58dg.tex","latex/memo/2025_01_18_816cb713be420512aad0g.tex")

if (not reader.validate_files_exist()):
    raise FileNotFoundError("One or more file were not found")

# question and memo content from latex files
question, memo = reader.read_files_tuple("latex/question/2025_01_18_ec019c9316885985d58dg.tex","latex/memo/2025_01_18_816cb713be420512aad0g.tex")

prompt = f"""
You're an automation tool designed for digitizing STEM question papers.
We have built an eLearning platform for grades 10, 11 and 12 students in south africa.
The platform focuses on Math, Physics and Chemistry. The platform's core feature is exam preparation.
The exam preparation feature allows users to prepare for exams by practicing answering questions
from previous question papers. Users will be graded on the platform and also have access to explanations
for each question. The platform is offered as a mobile app and a web app so in order to improve the user
experience we have limited the input options to either multiple-choice option selection or single text input
for numerical answers. This means although we are taking questions from past papers, we
need to optimize them by turning them into either multiple choice or single numeric answer type questions
without removing any detail or changing the question (just asking the question slightly differently to fit
the 2 input models). Our platform serves a question at a time on the screen to the user and depending
on the question, the user is expected to either select an option from multiple choices or
enter a numerical value (decimal, positive & negative integers, etc) in the text input so due to this,
we also want to ensure we optimize the questions for our platform by making sure each question is
made to be standalone and is independent of other questions while ensuring it does not change.
We use latex for representing our questions, multiple choice options and explanations that works
well with katex, this means latex code has to be structured differently and characters escaped correctly
for easy integration.

Use the following latex data for the question paper and marking guide to analyse and produce 
a perfect json model with list of questions.

<question_paper>
{question}
</question_paper>

<marking_guide>
{memo}
</marking_guide>

We will be focusing on Grade 10, 11 and 12 Math question papers.

<instructions>
1. Analyze the provided latex for question paper and marking guide.
2. Map questions in question paper to solutions in the marking guide.
3. For each question, if the answer to that question in the memo is a 
   simple and single numeric value such as 20.22, 4, 78.394, 1, 100 etc 
   then just make it numeric and leave as is. but if the answer to 
   that question is not a simple or single numeric value e.g x = 3 or y = 2,
   x + 3, x^2 - 4x + 2, then turn this question into a multiple choice 
   question, generate 3 options and get the fourth option from the marking 
   guide answer, layout options in a randomized fashion.
4. For each question, refer to the marking guide explanation and produce
   a slighly enhanced explanation (keep it short and understandable)
5. the final output should be json with a list of all formatted and 
   revised questions
6. Skip any questions that refers to an image, figure or table as we do not support that yet.
7. Ensure each question model is exactly like the <example_response> provided below without
   any added or subtracted properties.
8. The final output should be json structured as a list of question objects. No extra fields or properties.
</instructions>

<latex_formatting_example>
{sample_latex}
</latex_formatting_example>

Choose topics only from the following options
<maths_topics>
1. Functions; 
2. Number Patterns, Sequences & Series; 
3. Finance, Growth & Decay; 
4. Algebra; 
5. Differential Calculus; 
6. Probability; 
7. Euclidean Geometry and Measurement; 
8. Analytical Geometry; 
9. Trigonometry; 
10. Statistics;
</maths_topics>

<example_response>
{sample_question}
</example_response>
"""