# AI-Powered Quiz Generator – Specification Document

## 1. Overview
Build an intelligent system that transforms any PowerPoint (`.pptx`) into an interactive, scored multiple-choice quiz — powered by AI.

## 2. Problem Statement
- Educators and students struggle to quickly generate meaningful practice quizzes from existing study material.
- **Manual Effort** – Creating quiz questions from slides is tedious and time‑consuming.
- **No Feedback Loop** – Students answer questions but receive no explanation of why their answers are incorrect.
- **One‑size‑fits‑all** – Existing tools rarely support adaptive difficulty levels tailored to learner needs.

## 3. Objective
- Accept a `.pptx` file as AI input source.
- Let users choose number of questions (5–30).
- Support three difficulty levels: Simple, Medium, Complex.
- Generate well‑formed MCQs using AI (4 options each).
- Deliver an interactive quiz interface.
- Score answers and explain why wrong options are incorrect.

## 4. Scope

### In Scope
- PPT/PPTX file upload
- AI MCQ generation
- Difficulty level filtering
- Timed interactive quiz UI
- Score + detailed AI feedback

### Out of Scope
- Video/Audio files
- Essay/open‑ended questions
- User authentication system
- Multi‑language support

---

## 5. Functional Requirements

### FR‑01 – PPT File Input
- Accept `.pptx` uploads via file picker.
- Extract all text content from each slide.
- Display slide count and content preview.

### FR‑02 – Quiz Configuration
- Input: number of questions (min 5, max 30).
- Dropdown: Simple / Medium / Complex difficulty.
- 'Generate Quiz' button to trigger AI processing.

### FR‑03 – MCQ Generation
- AI generates questions relevant to slide content.
- Each question has exactly 4 options (A‑D).
- One correct answer; distractors are plausible.

### FR‑04 – Quiz Interface
- Display one question at a time (or paginated).
- Allow single‑answer selection per question.
- Submit/Next button to progress through quiz.

### FR‑05 – Scoring & Feedback
- Show final score (X / Total) upon completion.
- Highlight correct answer vs. student selection.
- AI‑generated explanation for each wrong answer.

### FR‑06 – UX Requirements
- Clean, mobile‑friendly responsive UI.
- Loading indicator during AI generation.
- Option to retake quiz or upload new PPT.

---

## 6. UI Mockups – What to Build

### Screen 1 – Upload (Page 7 of PDF)
- **File picker**: `.pptx` upload via drag‑drop or a Browse button.
- **Validation**: Reject non‑`.pptx` files; show a clear error state.
- **Slide count + preview**: Confirm parse worked – show slide count and a content preview.
- **Enable next step**: Keep Continue disabled until a file is parsed successfully.

### Screen 2 – Configuration (Page 8)
- **Question count**: Numeric input or slider, clamped between 5 and 30.
- **Difficulty control**: Simple / Medium / Complex – drives the AI prompt.
- **Generate action**: One button sends slide text + settings to the LLM.
- **Loading state**: Show a spinner / progress while the AI builds the quiz.

### Screen 3 – Quiz Interface (Page 9)
- **One question at a time**: Show the current question with its four options A‑D.
- **Single selection**: Only one option selectable; highlight the chosen one.
- **Progress + timer**: Show position (e.g., 3 of 10) and an optional countdown.
- **Navigation**: Previous / Next, and Submit on the final question.

### Screen 4 – Results (Page 10)
- **Final score**: Show score as X / Total and a percentage.
- **Answer comparison**: For each question, show the user's pick vs the correct answer.
- **AI explanations**: Explain WHY each wrong answer is wrong – the core feature.
- **Restart options**: Let users retake the quiz or upload a new deck.

---

## 7. Evaluation Criteria

| Area | Weight | Success Criterion |
|------|--------|-------------------|
| PPT Parsing & Input | 15% | Accurate text extraction from all slides |
| AI MCQ Generation | 25% | Relevant, well‑formed questions at correct difficulty |
| Quiz UI / UX | 20% | Responsive, intuitive, and error‑free interface |
| Scoring Accuracy | 15% | Correct score computation and answer display |
| AI Feedback Quality | 15% | Clear, meaningful explanations for wrong answers |
| Code Quality & Docs | 10% | Clean code, README, inline comments |

---

## 8. Deliverables
- Source code (GitHub)
- Working demo / deployed URL
- Project report (PDF)
- 5‑min video demo

---

## 9. Key Technical Considerations (from Page 4)
- Parse PowerPoint content using `python‑pptx` or similar libraries to extract slide text.
- Leverage an LLM (e.g., Claude, GPT) to generate MCQs with varied difficulty from extracted text.
- Build an intuitive React or HTML/CSS front‑end with real‑time quiz interaction and feedback display.

---

## 10. Quiz Attributes to Enforce (from Page 12)
Every AI‑generated quiz should satisfy these attributes so questions challenge real understanding:

- **Make all options plausible** – each option should carry enough correctness that it can't be dismissed outright, yet only one is truly defensible.
- **Balance length & specificity** – the correct answer shouldn't always be the longest; distractors can be detailed and still miss a crucial fit.
- **Add "best among goods" ambiguity** – more than one action may be reasonable, but the question forces the most defensible choice.
- **Verify every answer key** – ensure the answer marked correct is unambiguously correct, with no defensible second interpretation.
- **Use subtle distinctions** – telling the options apart should require genuine subject‑matter expertise, not surface‑level reading.
- **Cover the whole syllabus** – distribute questions evenly across every topic in the source deck.
- **Favor scenario‑based items** – prefer qualitative, scenario‑driven questions that test judgement over simple factual recall.
- **The goal** – reward genuine reasoning, not memorization; a well‑prepared student should still have to think.

---

## 11. Summary Flow
**Input:** `.pptx`  
**Process:** AI/LLM  
**Output:** Interactive Quiz