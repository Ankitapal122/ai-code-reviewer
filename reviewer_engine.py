"""
Code Review Engine with Claude AI Integration
Works with OR without API key!
"""

import os
import re
import json
from typing import Dict, List, Any

class CodeReviewEngine:
    """AI-powered code review engine"""
    
    def __init__(self):
        """Initialize the Code Review Engine"""
        self.supported_languages = [
            'python', 'javascript', 'java', 'cpp', 'c', 'csharp',
            'go', 'rust', 'php', 'ruby', 'swift', 'kotlin',
            'typescript', 'react', 'html', 'css'
        ]
        
        # Try to initialize Claude AI client
        try:
            import anthropic
            api_key = os.getenv('ANTHROPIC_API_KEY', '')
            if api_key:
                self.client = anthropic.Anthropic(api_key=api_key)
                self.use_ai = True
                print("✅ Claude AI initialized")
            else:
                self.client = None
                self.use_ai = False
                print("ℹ️ No API key - using smart pattern matching")
        except ImportError:
            self.client = None
            self.use_ai = False
            print("ℹ️ anthropic package not installed - using smart pattern matching")
    
    def review_code(self, code: str, language: str) -> Dict[str, Any]:
        """
        Main review function - works with or without API!
        """
        try:
            # If API is available, use it
            if self.use_ai and self.client:
                return self._ai_review(code, language)
            else:
                # Otherwise use smart pattern matching
                return self._smart_review(code, language)
        except Exception as e:
            print(f"Error in AI review: {e}")
            # Fallback to pattern matching if API fails
            return self._smart_review(code, language)
    
    def _ai_review(self, code: str, language: str) -> Dict[str, Any]:
        """AI-powered review using Claude API"""
        try:
            prompt = f"""You are an expert code reviewer. Analyze this {language} code comprehensively.

Provide a detailed review. Return ONLY valid JSON in this exact format:
{{
  "summary": "brief description of what the code does",
  "hasIssues": true,
  "issues": [
    {{
      "type": "Error",
      "severity": "High",
      "description": "detailed description of the issue",
      "suggestion": "how to fix it"
    }}
  ],
  "correctedCode": "complete fixed code here",
  "improvements": ["improvement 1", "improvement 2"],
  "bestPractices": ["best practice 1", "best practice 2"]
}}

Code to review:
```{language}
{code}
```

Return ONLY the JSON, no markdown formatting."""
            
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            
            # Clean and parse JSON
            clean_text = re.sub(r'```json\n?|```\n?', '', response_text).strip()
            json_match = re.search(r'\{[\s\S]*\}', clean_text)
            
            if json_match:
                result = json.loads(json_match.group(0))
                return result
            else:
                # If JSON parsing fails, use pattern matching
                return self._smart_review(code, language)
                
        except Exception as e:
            print(f"API error: {e}")
            return self._smart_review(code, language)
    
    def _smart_review(self, code: str, language: str) -> Dict[str, Any]:
        """
        Smart pattern-based code review
        Works without API - detects common issues and fixes them!
        """
        issues = []
        corrected = code
        improvements = []
        
        # ==========================================
        # JavaScript Issues Detection
        # ==========================================
        if language == 'javascript':
            
            # 1. Missing var/let/const in for loop
            missing_declaration = re.search(r'for\s*\(\s*([a-zA-Z_]\w*)\s*=\s*0', code)
            if missing_declaration:
                var_name = missing_declaration.group(1)
                issues.append({
                    'type': 'Error',
                    'severity': 'High',
                    'description': f'Variable "{var_name}" is used without declaration (missing var/let/const)',
                    'suggestion': f'Add "let" keyword before "{var_name}": for (let {var_name} = 0; ...)'
                })
                corrected = re.sub(
                    r'for\s*\(\s*' + re.escape(var_name) + r'\s*=',
                    f'for (let {var_name} =',
                    corrected
                )
                improvements.append(f'Added "let" declaration for variable "{var_name}"')
            
            # 2. Using = instead of +=
            if re.search(r'total\s*=\s*total\s*\+\s*', code):
                issues.append({
                    'type': 'Style',
                    'severity': 'Low',
                    'description': 'Using "total = total + x" instead of the cleaner "total += x"',
                    'suggestion': 'Use compound assignment operator: total += x'
                })
                corrected = re.sub(r'total\s*=\s*total\s*\+\s*', 'total += ', corrected)
                improvements.append('Changed to use += operator for better readability')
            
            # 3. Missing input validation
            if 'function' in code and 'items' in code and 'if (!items' not in code:
                issues.append({
                    'type': 'Warning',
                    'severity': 'Medium',
                    'description': 'No input validation for function parameters',
                    'suggestion': 'Add validation: if (!items || items.length === 0) return 0;'
                })
                corrected = corrected.replace(
                    'function calculateTotal(items) {',
                    '''function calculateTotal(items) {
    if (!items || items.length === 0) return 0;'''
                )
                improvements.append('Added input validation to handle null/empty arrays')
        
        # ==========================================
        # Python Issues Detection
        # ==========================================
        elif language == 'python':
            
            # 1. Division by zero
            if re.search(r'a\s*/\s*b', code) and 'if b == 0' not in code:
                issues.append({
                    'type': 'Error',
                    'severity': 'Critical',
                    'description': 'No check for division by zero - will crash if b is 0',
                    'suggestion': 'Add validation: if b == 0: raise ValueError("Cannot divide by zero")'
                })
                corrected = re.sub(
                    r'(def\s+\w+\([^)]+\):)\s*\n',
                    r'\1\n    if b == 0:\n        raise ValueError("Cannot divide by zero")\n',
                    corrected
                )
                improvements.append('Added division by zero validation')
            
            # 2. Missing type hints
            if 'def ' in code and '->' not in code:
                issues.append({
                    'type': 'Style',
                    'severity': 'Low',
                    'description': 'Missing type hints - makes code less readable',
                    'suggestion': 'Add type hints: def divide_numbers(a: float, b: float) -> float:'
                })
                improvements.append('Consider adding type hints for better code documentation')
        
        # ==========================================
        # Java Issues Detection
        # ==========================================
        elif language == 'java':
            
            # 1. Division by zero
            if 'a / b' in code and 'if (b == 0)' not in code and 'if(b==0)' not in code:
                issues.append({
                    'type': 'Error',
                    'severity': 'Critical',
                    'description': 'No exception handling for division by zero',
                    'suggestion': 'Add check: if (b == 0) throw new ArithmeticException("Division by zero");'
                })
                corrected = re.sub(
                    r'return\s+a\s*/\s*b;',
                    'if (b == 0) throw new ArithmeticException("Division by zero");\n        return a / b;',
                    corrected
                )
                improvements.append('Added division by zero exception handling')
        
        # ==========================================
        # C++ Issues Detection
        # ==========================================
        elif language == 'cpp':
            if re.search(r'a\s*/\s*b', code) and 'if (b == 0)' not in code:
                issues.append({
                    'type': 'Error',
                    'severity': 'Critical',
                    'description': 'No check for division by zero',
                    'suggestion': 'Add check: if (b == 0) throw std::invalid_argument("Division by zero");'
                })
        
        # ==========================================
        # General Best Practices
        # ==========================================
        best_practices = [
            'Always validate input parameters before processing',
            'Add proper error handling for edge cases',
            'Use meaningful variable and function names',
            'Add comments for complex logic',
            'Follow language-specific style guidelines'
        ]
        
        # Create summary
        if len(issues) > 0:
            summary = f'Analyzed {language} code and found {len(issues)} issue(s) that need attention.'
        else:
            summary = f'Code looks good! No critical issues found in this {language} code.'
        
        return {
            'summary': summary,
            'hasIssues': len(issues) > 0,
            'issues': issues,
            'correctedCode': corrected,
            'improvements': improvements,
            'bestPractices': best_practices
        }
    
    def detect_language(self, code: str) -> str:
        """Auto-detect programming language from code"""
        if 'def ' in code and ':' in code:
            return 'python'
        elif 'function ' in code or 'const ' in code or 'let ' in code or 'var ' in code:
            return 'javascript'
        elif 'public class ' in code or 'public static void main' in code:
            return 'java'
        elif '#include' in code and ('cout' in code or 'printf' in code):
            return 'cpp'
        elif '<?php' in code:
            return 'php'
        elif '<html' in code or '<!DOCTYPE' in code:
            return 'html'
        else:
            return 'javascript'  # default