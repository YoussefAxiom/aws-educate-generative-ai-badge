# AWS Educate Introduction to Generative AI — Training Badge

The badge record for the **AWS Educate Introduction to Generative AI - Training Badge**, issued by Amazon Web Services Training and Certification on 29 December 2026, plus a small checker that keeps the record honest.

**Badge (Credly):** https://www.credly.com/badges/e74a0e43-d5b0-443f-b81b-4be46c0e4282

| | |
| --- | --- |
| Issuer | Amazon Web Services Training and Certification |
| Issued to | Youssef Hamdy |
| Issued on | 29 December 2026 |
| Earning criteria | Successfully pass the AWS Educate Introduction to Generative AI assessment |
| Skills on the badge | AI · AI and ML on AWS – Foundational · AWS Cloud · Amazon Web Services (AWS) |

## What is in this repository

| file | what it is |
| --- | --- |
| `badge/badge.json` | the badge record, read from the Credly page on 29 December 2026 |
| `src/verify_badge.py` | checks the record: every field present, a real Credly badge URL, a real date that is not in the future, at least three skills |
| `tests/test_verify_badge.py` | 8 tests, one broken record per rule |

```bash
python3 src/verify_badge.py     # RESULT: PASS - the record is complete ...
python3 -m unittest discover -s tests
```

## Why a repository for a badge

A badge link is a claim: "this was issued, to this person, on this date, for this". A record plus a checker turns the claim into something that fails loudly when it is edited by half. The checker does not call Credly; the record was read from the badge page by hand, and `verified_on` says when.

The hands-on work behind the subject of this badge lives in a separate repository: [cs-course-projects/aws-educate/generative-ai](https://github.com/YoussefAxiom/cs-course-projects/tree/main/aws-educate/generative-ai) — six prompts with evaluation criteria and risks, and an honest empty evaluation sheet, because nothing there was run through a model.

---

# AWS Educate Introduction to Generative AI — بادج تدريبي

سجل البادج **AWS Educate Introduction to Generative AI - Training Badge**، صادر من Amazon Web Services Training and Certification بتاريخ ٢٩ ديسمبر ٢٠٢٦، ومعه سكربت صغير بيخلّي السجل أمين.

**البادج على Credly:** https://www.credly.com/badges/e74a0e43-d5b0-443f-b81b-4be46c0e4282

| | |
| --- | --- |
| الجهة | Amazon Web Services Training and Certification |
| صادر إلى | Youssef Hamdy |
| تاريخ الإصدار | ٢٩ ديسمبر ٢٠٢٦ |
| شرط الحصول | اجتياز تقييم AWS Educate Introduction to Generative AI |
| المهارات على البادج | AI · AI and ML on AWS – Foundational · AWS Cloud · Amazon Web Services (AWS) |

## الملفات

- `badge/badge.json` — سجل البادج، متقرؤ من صفحة Credly يوم ٢٩ ديسمبر ٢٠٢٦.
- `src/verify_badge.py` — بيتأكد إن كل حقل موجود، واللينك لينك بادج Credly حقيقي، والتاريخ تاريخ فعلي ومش في المستقبل، وفيه ٣ مهارات على الأقل.
- `tests/test_verify_badge.py` — ٨ اختبارات، وكل قاعدة ليها نسخة مكسورة.

## ليه ريبو لبادج

لينك البادج ادعاء: "اتصدر، لفلان، في التاريخ ده، عشان كذا". سجل + فاحص بيحوّلوا الادعاء لحاجة بتفشل بصوت عالي لو اتعدلت نصها. الفاحص مابيكلمش Credly؛ السجل اتقرأ من صفحة البادج باليد، و`verified_on` بيقول امتى.

الشغل العملي اللي ورا موضوع البادج موجود في ريبو تاني: [cs-course-projects/aws-educate/generative-ai](https://github.com/YoussefAxiom/cs-course-projects/tree/main/aws-educate/generative-ai) — ٦ توجيهات بمعايير تقييم ومخاطر، وورقة تقييم فاضية بقصد، لأن مفيش حاجة هناك اتشغلت على نموذج.

## Interview question

**A badge says you passed an assessment. What does that prove, and what does the repository add?**

It proves an assessment was passed on a date, and nothing about whether the material stuck. The repository adds two things the badge cannot: a checker that keeps the record itself honest (every field present, a real Credly URL, a real date that is not in the future, at least three skills), and a hands-on project on the same subject in cs-course-projects, where the prompt-design and evaluation criteria are actually applied.

## A second piece: answering from a document, with the source

`src/doc_qa.py` is the smallest honest version of retrieval-augmented answering: split a document into passages, rank them against the question, return the best passage with a `file:line-line` citation, and refuse when nothing matches. It prints the structured prompt you would send to a model, with the retrieved passage as its context and an instruction to answer only from that context.

```bash
python3 src/doc_qa.py "what are the earning criteria" README.md
python3 -m unittest discover -s tests -v      # 7 tests
```

Real run on this repository's own README: source `README.md:7-13`, and the passage returned is the badge table that carries the earning criteria row.

Three decisions worth naming: a heading on its own is glued to the paragraph it introduces, because a label is not an answer; a term that appears in few passages counts for more than one that appears everywhere; and an unrelated question returns `not found` with the reason, instead of the nearest paragraph dressed up as an answer.

## Interview question: when is RAG the right choice, and when is fine-tuning?

RAG when the knowledge changes, is private, or needs a citation - the model reads the passage at question time, so updating a document updates the answer and the answer can point at its source. Fine-tuning when the gap is behaviour rather than facts: a format, a tone, a task the base model cannot follow even with the facts in front of it. Fine-tuning does not reliably teach new facts, and RAG cannot fix a model that will not follow instructions, so the question to ask first is "is the problem what it knows or what it does".
