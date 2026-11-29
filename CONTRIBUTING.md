# Contributing

This repository documents AVIRA security features. To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improve-docs`)
3. Make your changes
4. Commit (`git commit -m "docs: improve X"`)
5. Push (`git push origin feature/improve-docs`)
6. Open a Pull Request

## Documentation Style

- Use clear headings and code blocks
- Include usage examples for every feature
- Mark production warnings with `> ⚠️`
- Keep `docs/` files focused on one topic each

## Security Notes

- Never commit real secrets, keys, or passwords
- `AUTH_DISABLED` and `JWT_SECRET` defaults are for development only
- OTP pinned code `7519` is for testing/Scenario 01 only
