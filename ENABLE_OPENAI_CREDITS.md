# How to Enable OpenAI API Credits

## Step-by-Step Guide

### Option 1: Add Credits to Your Current API Key (5 minutes)

1. **Visit OpenAI Billing Page:**
   - Go to: https://platform.openai.com/account/billing
   - Log in with your OpenAI account

2. **Add Payment Method:**
   - Click "Payment methods"
   - Add a credit/debit card

3. **Add Credits:**
   - Click "Add to credit balance"
   - Recommended: Start with $5-10
   - Click "Continue" and complete payment

4. **Verify:**
   - Check that your balance shows the added amount
   - Your API key will work immediately!

5. **Test in Your App:**
   - Frontend should already be running
   - Try chatting with the AI assistant
   - It should work now!

---

### Option 2: Create New API Key with Credits (10 minutes)

If you want to use a fresh API key or different account:

1. **Go to OpenAI API Keys:**
   - Visit: https://platform.openai.com/api-keys
   - Log in (or create new account)

2. **Set Up Billing First:**
   - Go to: https://platform.openai.com/account/billing
   - Add payment method
   - Add credits ($5-10 minimum recommended)

3. **Create New API Key:**
   - Back to: https://platform.openai.com/api-keys
   - Click "Create new secret key"
   - Give it a name (e.g., "Todo App")
   - **IMPORTANT:** Copy the key immediately (you can't see it again!)

4. **Update Your App:**
   ```bash
   # Open this file:
   backend/.env

   # Replace the OPENAI_API_KEY line:
   OPENAI_API_KEY="sk-proj-YOUR-NEW-KEY-HERE"
   ```

5. **Restart Backend:**
   ```bash
   # Stop current backend (Ctrl+C if running in terminal)
   # Or kill the process:
   netstat -ano | findstr :8000
   taskkill /PID <process_id> /F

   # Start backend again:
   cd backend
   python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Test It:**
   - Go to http://localhost:3000
   - Try the chat assistant
   - Should work now!

---

## Quick Reference

### Pricing (as of 2026)
- **gpt-4o-mini:** ~$0.15 per 1M input tokens, ~$0.60 per 1M output tokens
- **Estimated cost:** ~$0.01-0.05 per chat interaction
- **$5 credit:** Hundreds to thousands of chat messages

### What You Need
- OpenAI account (free to create)
- Credit/debit card
- Minimum $5 credit recommended

### Links
- 🔑 API Keys: https://platform.openai.com/api-keys
- 💳 Billing: https://platform.openai.com/account/billing
- 📊 Usage: https://platform.openai.com/account/usage
- 📚 Documentation: https://platform.openai.com/docs

---

## Troubleshooting

### Issue: "Invalid API key"
**Solution:** Make sure you copied the full key including `sk-proj-...`

### Issue: "Quota exceeded" still appears
**Solution:**
1. Verify credits were added at billing page
2. Wait 1-2 minutes for changes to propagate
3. Restart backend server
4. Try again

### Issue: Can't find billing page
**Solution:**
1. Go to https://platform.openai.com
2. Click your profile (top-right)
3. Select "Billing"

### Issue: Payment declined
**Solution:**
1. Check card details are correct
2. Contact your bank if needed
3. Try a different payment method

---

## After Adding Credits

Once credits are added, your app will:
- ✅ Process chat messages through AI
- ✅ Execute tool calls (create, list, update, delete tasks)
- ✅ Provide natural language responses
- ✅ Remember conversation context

**The AI assistant will be fully functional!** 🎉

---

## Cost Management Tips

1. **Monitor Usage:**
   - Check: https://platform.openai.com/account/usage
   - Set up usage alerts in billing settings

2. **Set Spending Limits:**
   - Go to billing settings
   - Set monthly budget limit

3. **Start Small:**
   - Add $5-10 initially
   - Monitor for a few days
   - Add more if needed

---

## Current Status

Your app is ready and waiting for credits:
- ✅ Backend running
- ✅ AI model configured (gpt-4o-mini)
- ✅ Error handling in place
- ✅ All other features working

**Just add credits and you're good to go!** 🚀
