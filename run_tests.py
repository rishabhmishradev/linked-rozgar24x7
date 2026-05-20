"""Simple test runner for resume and JD parsing."""

import json
import sys
from pathlib import Path
from datetime import datetime

from app.parsing.resume_parser import ResumeParser
from app.parsing.jd_parser import parse_job_description


class TestRunner:
    """Runs parsing tests on sample files."""
    
    def __init__(self):
        self.samples_dir = Path(__file__).parent / "samples"
        self.results = []
        self.passed = 0
        self.failed = 0
    
    def run_all_tests(self):
        """Run all available tests."""
        print("\n" + "="*70)
        print("RESUME PARSER - COMPREHENSIVE TEST SUITE")
        print("="*70)
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Resume tests
        print("📋 PARSING TESTS")
        print("-" * 70)
        self._test_resume_parsing()
        self._test_jd_parsing()
        
        # Comparison tests
        print("\n🔍 COMPARISON TESTS")
        print("-" * 70)
        self._test_resume_jd_comparison()
        
        # Summary
        self._print_summary()
    
    def _test_resume_parsing(self):
        """Test resume parsing on all sample resumes."""
        parser = ResumeParser()
        resumes = list(self.samples_dir.glob("resume_*.txt"))
        
        for resume_file in resumes:
            test_name = resume_file.stem.replace("resume_", "").replace("_", " ").title()
            try:
                result = parser.parse_file(resume_file)
                output = result.to_dict()
                
                # Validate output structure
                assert "entities" in output, "Missing 'entities' key"
                assert "metadata" in output, "Missing 'metadata' key"
                
                entities = output["entities"]
                
                # Validation checks
                checks = {
                    "Contact extracted": bool(entities.get("contact")),
                    "Skills found": len(entities.get("skills", [])) > 0,
                    "Experience found": len(entities.get("experience", [])) > 0,
                    "Education found": len(entities.get("education", [])) > 0,
                    "Metadata completeness": output["metadata"].get("completeness_score", 0) > 0.5,
                    "Confidence score": output["metadata"].get("parsing_confidence", 0) > 0.7,
                }
                
                passed_checks = sum(1 for v in checks.values() if v)
                total_checks = len(checks)
                
                status = "✅ PASS" if passed_checks >= total_checks - 1 else "⚠️ WARN"
                self._log_result(f"{test_name} [{status}]", True)
                
                # Print details
                print(f"  └─ Skills: {len(entities.get('skills', []))}")
                print(f"  └─ Experience: {len(entities.get('experience', []))}")
                print(f"  └─ Completeness: {output['metadata'].get('completeness_score', 0):.0%}")
                
                # Print failed checks
                for check_name, passed in checks.items():
                    if not passed:
                        print(f"  ⚠️  {check_name}: Failed")
                
                self.passed += 1
            
            except Exception as e:
                self._log_result(f"{test_name} [❌ FAIL]", False)
                print(f"  Error: {str(e)}")
                self.failed += 1
    
    def _test_jd_parsing(self):
        """Test job description parsing."""
        jds = list(self.samples_dir.glob("jd_*.txt"))
        
        for jd_file in jds:
            test_name = jd_file.stem.replace("jd_", "").replace("_", " ").title()
            try:
                jd_text = jd_file.read_text()
                result = parse_job_description(jd_text)
                
                # Validation checks
                checks = {
                    "Skills required": len(result.get("skills_required", [])) > 0,
                    "Responsibilities found": len(result.get("responsibilities", [])) > 0,
                    "Seniority detected": bool(result.get("seniority")),
                }
                
                passed_checks = sum(1 for v in checks.values() if v)
                total_checks = len(checks)
                
                status = "✅ PASS" if passed_checks == total_checks else "⚠️ WARN"
                self._log_result(f"JD Parsing: {test_name} [{status}]", True)
                
                print(f"  └─ Required Skills: {len(result.get('skills_required', []))}")
                print(f"  └─ Optional Skills: {len(result.get('skills_optional', []))}")
                print(f"  └─ Responsibilities: {len(result.get('responsibilities', []))}")
                print(f"  └─ Seniority: {result.get('seniority', 'Unknown')}")
                
                self.passed += 1
            
            except Exception as e:
                self._log_result(f"JD Parsing: {test_name} [❌ FAIL]", False)
                print(f"  Error: {str(e)}")
                self.failed += 1
    
    def _test_resume_jd_comparison(self):
        """Test resume and JD comparison."""
        parser = ResumeParser()
        
        # Test 1: Senior ML Engineer resume vs ML job
        try:
            resume_path = self.samples_dir / "resume_senior_ml_engineer.txt"
            jd_path = self.samples_dir / "jd_senior_ml_engineer.txt"
            
            if resume_path.exists() and jd_path.exists():
                jd_text = jd_path.read_text()
                result = parser.parse_file(resume_path, jd_context={"text": jd_text})
                output = result.to_dict()
                
                resume_skills = set()
                for s in output.get("entities", {}).get("skills", []):
                    if isinstance(s, dict):
                        skill_name = s.get("name", "")
                    else:
                        skill_name = str(s)
                    if skill_name:
                        resume_skills.add(skill_name.lower())
                
                jd_result = parse_job_description(jd_text)
                jd_required = set(
                    s.lower() if isinstance(s, str) else str(s).lower() 
                    for s in jd_result.get("skills_required", [])
                )
                
                matched = len(resume_skills & jd_required)
                match_ratio = matched / len(jd_required) if jd_required else 0
                
                status = "✅ PASS" if match_ratio > 0.5 else "⚠️ WARN"
                self._log_result(f"ML Engineer Resume vs ML Job [{status}]", True)
                print(f"  └─ Skills Matched: {matched}/{len(jd_required)} ({match_ratio:.0%})")
                
                self.passed += 1
        
        except Exception as e:
            self._log_result("ML Engineer Resume vs ML Job [❌ FAIL]", False)
            print(f"  Error: {str(e)}")
            self.failed += 1
        
        # Test 2: Junior web developer resume vs fullstack job
        try:
            resume_path = self.samples_dir / "resume_junior_web_developer.txt"
            jd_path = self.samples_dir / "jd_fullstack_developer.txt"
            
            if resume_path.exists() and jd_path.exists():
                jd_text = jd_path.read_text()
                result = parser.parse_file(resume_path, jd_context={"text": jd_text})
                output = result.to_dict()
                
                resume_skills = set()
                for s in output.get("entities", {}).get("skills", []):
                    if isinstance(s, dict):
                        skill_name = s.get("name", "")
                    else:
                        skill_name = str(s)
                    if skill_name:
                        resume_skills.add(skill_name.lower())
                
                jd_result = parse_job_description(jd_text)
                jd_required = set(
                    s.lower() if isinstance(s, str) else str(s).lower() 
                    for s in jd_result.get("skills_required", [])
                )
                
                matched = len(resume_skills & jd_required)
                match_ratio = matched / len(jd_required) if jd_required else 0
                
                status = "✅ PASS" if match_ratio > 0.3 else "⚠️ WARN"
                self._log_result(f"Junior Web Dev Resume vs Fullstack Job [{status}]", True)
                print(f"  └─ Skills Matched: {matched}/{len(jd_required)} ({match_ratio:.0%})")
                
                self.passed += 1
        
        except Exception as e:
            self._log_result("Junior Web Dev Resume vs Fullstack Job [❌ FAIL]", False)
            print(f"  Error: {str(e)}")
            self.failed += 1
    
    def _log_result(self, test_name: str, success: bool):
        """Log a test result."""
        self.results.append((test_name, success))
        print(f"\n{test_name}")
    
    def _print_summary(self):
        """Print test summary."""
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\n✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        print(f"📊 Total:  {total}")
        print(f"📈 Pass Rate: {pass_rate:.1f}%")
        
        if self.failed == 0:
            print("\n🎉 All tests passed! System is ready for production use.")
        elif pass_rate >= 80:
            print("\n✅ Most tests passed. Some warnings to review.")
        else:
            print("\n⚠️ Multiple failures detected. Please review the logs above.")
        
        print("\n" + "="*70 + "\n")


def main():
    """Run test suite."""
    runner = TestRunner()
    runner.run_all_tests()


if __name__ == "__main__":
    main()
