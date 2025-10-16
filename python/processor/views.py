import csv
import io
import os
import time
import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

try:
    import openai
except Exception:
    openai = None

from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
if openai and OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

VALID_CATEGORIES = [
    "Electronics",
    "Fashion & Apparel",
    "Home & Living",
    "Sports & Outdoors",
    "Books & Media",
    "Health & Beauty",
    "Food & Beverage",
    "Toys & Games",
    "Automotive",
    "Other",
]

# Simple keyword fallback mapping
FALLBACK_KEYWORDS = {
    'Electronics': ['iphone', 'smartphone', 'laptop', 'camera', 'charger', 'airpods'],
    'Fashion & Apparel': ['t-shirt', 'jeans', 'dress', 'apparel', 'shirt', 'adidas', 'nike'],
    'Home & Living': ['frying pan', 'pan', 'mattress', 'pillow', 'kitchen', 'cookware'],
    'Sports & Outdoors': ['soccer', 'ball', 'yoga', 'tennis', 'golf', 'fifa'],
    'Books & Media': ['book', 'novel', 'box set', 'harry potter', 'dvd'],
    'Health & Beauty': ['vitamin', 'skincare', 'soap', 'shampoo'],
    'Food & Beverage': ['tea', 'coffee', 'chocolate', 'snack'],
    'Toys & Games': ['lego', 'toy', 'game', 'board game'],
    'Automotive': ['car', 'motor', 'engine', 'tyre', 'tire'],
}

MODEL = os.environ.get('OPENAI_MODEL', 'gpt-4o-mini')
BATCH_SIZE = int(os.environ.get('BATCH_SIZE', '16'))


def keyword_fallback(name, description):
    text = (name or '') + ' ' + (description or '')
    text = text.lower()
    for cat, kws in FALLBACK_KEYWORDS.items():
        for kw in kws:
            if kw in text:
                return cat, 0.75
    return 'Other', 0.5


def build_prompt(items):
    lines = [
        'You are a product categorization assistant. Return a JSON array with fields: category (one of the provided valid categories) and confidence (0.0-1.0).',
        'Do NOT invent categories. Only use one of the valid categories.',
        'Return ONLY a JSON array in the same order as the input products.',
        '',
        'Valid categories: ' + ', '.join(VALID_CATEGORIES),
        '',
        'Products:'
    ]
    for it in items:
        name = it.get('name') or ''
        desc = it.get('description') or ''
        lines.append(f"- {name}: {desc}")
    return '\n'.join(lines)


def call_openai_batch(items):
    if not openai:
        raise RuntimeError('openai library not available')

    user_msg = build_prompt(items)

    attempts = 0
    while attempts < 3:
        try:
            resp = openai.ChatCompletion.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": user_msg},
                ],
                max_tokens=512,
                temperature=0.0,
            )
            return resp
        except Exception:
            attempts += 1
            time.sleep(1.5 ** attempts)
    raise RuntimeError('OpenAI API failed after retries')


def parse_openai_response(resp, count):
    # extract and try to load JSON array
    text = None
    try:
        text = resp['choices'][0]['message']['content']
    except Exception:
        raise RuntimeError('Invalid response structure from OpenAI')

    try:
        parsed = json.loads(text)
    except Exception:
        # try to find first '['
        idx = text.find('[') if isinstance(text, str) else -1
        if idx >= 0:
            try:
                parsed = json.loads(text[idx:])
            except Exception:
                raise
        else:
            raise

    if not isinstance(parsed, list) or len(parsed) < count:
        raise RuntimeError('Parsed response length mismatch')
    return parsed


def upload_view(request):
    return render(request, 'processor/upload.html')

@csrf_exempt
@require_POST
def process_csv(request):
    start = time.time()
    f = request.FILES.get('file')
    if not f:
        return JsonResponse({'error': 'file is required'}, status=400)
        
    # Check if request wants JSON response
    want_json = request.content_type == 'application/json' or request.headers.get('Accept') == 'application/json'

    decoded = io.TextIOWrapper(f.file, encoding='utf-8', errors='replace')
    reader = csv.DictReader(decoded)

    total = 0
    successful = 0
    failed = 0
    flagged = 0
    distribution = dict.fromkeys(VALID_CATEGORIES, 0)
    failures = []

    batch = []
    items_out = []

    token_usage = 0

    for row in reader:
        total += 1
        name = row.get('name')
        description = row.get('description')
        batch.append({'name': name, 'description': description})

        if len(batch) >= BATCH_SIZE:
            try:
                resp = call_openai_batch(batch)
                parsed = parse_openai_response(resp, len(batch))
                # accumulate token usage if provided
                usage = resp.get('usage') or {}
                token_usage += int(usage.get('total_tokens', 0)) if usage.get('total_tokens') else 0
                for i, out in enumerate(parsed[: len(batch)]):
                    category = out.get('category')
                    confidence = float(out.get('confidence', 0))
                    used_fallback = False
                    if category not in VALID_CATEGORIES:
                        category, confidence = keyword_fallback(batch[i]['name'], batch[i]['description'])
                        used_fallback = True

                    if confidence < 0.7:
                        flagged += 1
                    else:
                        successful += 1

                    distribution[category] = distribution.get(category, 0) + 1
                    items_out.append({'product': batch[i]['name'], 'category': category, 'confidence': confidence, 'fallback_used': used_fallback})
            except Exception as e:
                for it in batch:
                    failed += 1
                    fb_cat, _ = keyword_fallback(it['name'], it['description'])
                    distribution[fb_cat] = distribution.get(fb_cat, 0) + 1
                    failures.append({'product': it['name'], 'reason': str(e), 'fallback_used': True})
            batch = []

    if batch:
        try:
            resp = call_openai_batch(batch)
            parsed = parse_openai_response(resp, len(batch))
            usage = resp.get('usage') or {}
            token_usage += int(usage.get('total_tokens', 0)) if usage.get('total_tokens') else 0
            for i, out in enumerate(parsed[: len(batch)]):
                category = out.get('category')
                confidence = float(out.get('confidence', 0))
                used_fallback = False
                if category not in VALID_CATEGORIES:
                    category, confidence = keyword_fallback(batch[i]['name'], batch[i]['description'])
                    used_fallback = True

                if confidence < 0.7:
                    flagged += 1
                else:
                    successful += 1

                distribution[category] = distribution.get(category, 0) + 1
                items_out.append({'product': batch[i]['name'], 'category': category, 'confidence': confidence, 'fallback_used': used_fallback})
        except Exception as e:
            for it in batch:
                failed += 1
                fb_cat, _ = keyword_fallback(it['name'], it['description'])
                distribution[fb_cat] = distribution.get(fb_cat, 0) + 1
                failures.append({'product': it['name'], 'reason': str(e), 'fallback_used': True})

    processing_time = time.time() - start
    # cost per 1k tokens (USD), default low example — override via COST_PER_1K_TOKENS_USD env var
    cost_per_1k = float(os.environ.get('COST_PER_1K_TOKENS_USD', '0.002'))
    api_cost = (token_usage / 1000.0) * cost_per_1k
    api_cost_estimate = f"${api_cost:.5f}"

    summary = {
        'total_processed': total,
        'successful': successful,
        'failed': failed,
        'flagged_for_review': flagged,
        'processing_time': f"{processing_time:.2f}s",
        'api_cost_estimate': api_cost_estimate,
    }

    result = {
        'summary': summary,
        'category_distribution': distribution,
        'failures': failures,
        'items': items_out,
    }

    if want_json:
        return JsonResponse(result)
    return render(request, 'processor/upload.html', {'results': result})
