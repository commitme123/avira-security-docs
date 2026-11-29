# Arabic Beneficiary Disambiguation

File: `src/shared/auth_state.py`

## Overview

Resolves transfer beneficiaries from spoken Arabic telephony transcripts. Handles Gulf dialect, monetary amounts, account digits, ordinals, and name matching.

## Spoken Arabic OTP Normalization

`normalize_spoken_otp(verbal_input)` converts verbal input to a 4-digit ASCII string:

- Spoken Arabic words: "سبعة، خمسة، واحد، تسعة" → `7519`
- Eastern Arabic numerals: "٧٥١٩" → `7519`
- Western ASCII: "7519" → `7519`
- Strips courtesy phrases: "لحظة واحدة", "وصل الرمز", "الرمز هو"
- Strips conjunction "و" ("وخمسة" → `5`)
- Strips English digit words: "seven five one nine" → `7519`
- Raises `ValueError` if result is not exactly 4 digits (configurable)

## Beneficiary Resolution

`resolve_beneficiary(customer, query)` attempts resolution in order:

1. **Ordinal position** — "الأولى", "الثانية", "للأولى", etc.
2. **Account ending digits** — digit sequences >= 4 digits (excluding monetary amounts like "250" or "43") matched against `account_number_masked[-4:]`
3. **Name tokens** — Gulf carrier verb stripping ("أبي", "أحول", "ودي"), preposition stripping ("حق", "إلى"), monetary stopword stripping ("مبلغ", "ريال"), then name/nickname token matching

## Stopwords & Preprocessing

- **Gulf carrier verbs:** "أبي", "أحول", "ودي", "طرش", "أرسل", etc.
- **Directional prepositions:** "حق", "إلى", "لحساب", "من", etc.
- **Monetary stopwords:** "مبلغ", "ريال", "درهم", "قطري", etc.
- **Telephony fillers:** "المستفيد", "شكرا", "لو سمحت", "من فضلك", etc.

Attached Lam ("لـ", "ل", "لل") is stripped while preserving root Lams.

## Disambiguation

When multiple candidates match, an Arabic clarification prompt is generated:

```
حاضر يا [customer_first_name]. بالاطلاع على قائمة المستفيدين المسجلين لديك، 
يوجد مستفيدان باسم [name]: الأولى [name1] على حساب ينتهي بـ [last4]، 
والثانية [name2] على حساب ينتهي بـ [last4]. أيهما تقصدين؟
```

## Resolution Statuses

| Status | Meaning |
|--------|---------|
| `STATUS_UNIQUE` | Exactly one beneficiary resolved |
| `STATUS_AMBIGUOUS` | Multiple candidates; `candidates` and `prompt_text` populated |
| `STATUS_NOT_FOUND` | No match |

## Usage Example

```python
from src.shared.auth_state import resolve_beneficiary
from src.shared.banking_models import CustomerRecord

customer = CustomerRecord(...)
result = resolve_beneficiary(customer, "أحول للأولى")

if result.status == "STATUS_UNIQUE":
    print(f"Resolved: {result.beneficiary.full_name} ({result.resolved_account})")
elif result.status == "STATUS_AMBIGUOUS":
    print(result.prompt_text)  # Arabic clarification prompt
```
