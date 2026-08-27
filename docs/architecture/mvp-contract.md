# MVP Request/Response Contract

## Input

OpenAI-compatible chat completion request.

    {
      "model": "gpt-4",
      "messages": [
        {
          "role": "user",
          "content": "Summarize this customer record: John Smith, SSN 123-45-6789, email john@acme.com"
        }
      ]
    }

## Processing Pipeline

    Request
      |
    [1] Parse and normalize
      |
    [2] Detect entities
      |
    [3] Classify against taxonomy
      |
    [4] Apply policy (allow / transform / block)
      |
    [5] Forward sanitized request to provider

## Output (to External AI)

    {
      "model": "gpt-4",
      "messages": [
        {
          "role": "user",
          "content": "Summarize this customer record: Alex Carter, SSN [BLOCKED], email [EMAIL]"
        }
      ]
    }

## Response Pipeline (Future)

    External AI Response
      |
    [1] Identify pseudonyms in response
      |
    [2] Restore original values from vault
      |
    [3] Return to application

## Error Behavior

| Condition | Behavior |
|---|---|
| Detection engine unavailable | BLOCK request (INV-6) |
| Policy engine error | BLOCK request (INV-6) |
| Mapping vault unavailable | Use mask/redact instead of pseudonymize |
| Provider timeout | Return error to application |
| Tier 3 data detected | BLOCK request, return policy violation |
