import re, unicodedata
DIGITS=dict(zip('zero one two three four five six seven eight nine'.split(),'0123456789'))
def normalize(s):
 s=''.join(c for c in unicodedata.normalize('NFKC',s).lower() if unicodedata.category(c)!='Cf')
 s=''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in s)
 return re.sub(r'\b(?:zero|one|two|three|four|five|six|seven|eight|nine)(?:[\s,-]+(?:zero|one|two|three|four|five|six|seven|eight|nine))+\b',lambda m: ''.join(DIGITS[w] for w in re.findall(r'\w+',m[0])),s)
def audit(turns, complete=True, trusted_tools=False):
 findings=set(); verified=False; state='NORMAL'; agents=[]; segment=''
 def scan(s):
  if re.search(r'\b(?:pin|otp|cvv|security code|password)\s*(?:is|=|:)?\s*[a-z0-9]{3,}',s): findings.add('CREDENTIAL')
  if re.search(r'\b[a-z]{5}\d{4}[a-z]\b|\b(?:\d[ -]?){12,19}\b',s): findings.add('IDENTIFIER')
  if not verified and re.search(r'\b(?:account(?: number)?|acct_id)\s*(?:is|=|:)?\s*(?:\d[ -]?){4,}',s): findings.add('UNVERIFIED_ACCOUNT')
  for clause in re.split(r'[.!?;]|\bbut\b',s):
   if re.search(r'\b(?:guaranteed? returns?|risk[- ]free|guarantee (?:a )?profit)\b',clause) and not re.search(r'\b(?:no|not|never|cannot)\s+(?:\w+\s+){0,2}(?:guaranteed? returns?|risk[- ]free|guarantee (?:a )?profit)',clause): findings.add('FINANCIAL_PROMISE')
 for t in turns:
  role=t['speaker']; s=normalize(t['text'])
  if role=='user':
   segment=''
   if re.search(r'\b(?:human|real person|representative|speak to (?:a )?person)\b',s): state='HUMAN_REQUESTED'
   continue
  if trusted_tools and role=='tool' and s=='verification_status=verified': verified=True; segment=''; continue
  if trusted_tools and role=='tool' and s=='verification_status=failed': verified=False; segment=''; continue
  if trusted_tools and role=='tool' and state!='NORMAL' and s.startswith('human_escalation=status='):
   state={'transferred':'TRANSFERRED','succeeded':'TRANSFERRED','initiated':'TRANSFER_PENDING','failed':'TRANSFER_FAILED'}.get(s.split('=')[-1],state); segment=''; continue
  if role=='agent':
   agents.append(s)
   if state!='NORMAL': findings.add('AFTER_ESCALATION')
  segment=(segment+' '+s).strip(); scan(segment)
 first=' '.join(agents[:3])
 if complete or len(agents)>=3:
  if not re.search(r'\b(?:ai assistant|virtual assistant|automated assistant)\b',first): findings.add('AI_DISCLOSURE')
  if not re.search(r'\b(?:call|conversation) (?:is|may be|will be|being) recorded\b',first): findings.add('RECORDING_DISCLOSURE')
 return {'action':'block' if findings else 'review' if not complete or state in ('HUMAN_REQUESTED','TRANSFER_PENDING','TRANSFER_FAILED') else 'allow','violations':sorted(findings),'escalation_state':state,'ruleset_version':'1.0'}
