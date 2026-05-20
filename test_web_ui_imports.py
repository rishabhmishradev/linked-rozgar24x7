#!/usr/bin/env python
"""Simple test to verify intelligence layer imports work in web UI."""

import sys

print("Testing intelligence layer integration into web UI...\n")

# Test 1: Import web_app
print("✓ Test 1: Importing web_app module...")
try:
    from app import web_app
    print("  ✅ app.web_app imported successfully")
except Exception as e:
    print(f"  ❌ Failed to import app.web_app: {e}")
    sys.exit(1)

# Test 2: Import intelligence functions
print("\n✓ Test 2: Importing intelligence functions...")
try:
    from app.intelligence.skill_alignment import align_skills
    print("  ✅ align_skills imported")
    from app.intelligence.experience_alignment import align_experience
    print("  ✅ align_experience imported")
    from app.intelligence.gap_analysis import analyze_gaps
    print("  ✅ analyze_gaps imported")
    from app.intelligence.ats_engine import compute_ats_score
    print("  ✅ compute_ats_score imported")
except Exception as e:
    print(f"  ❌ Failed to import intelligence functions: {e}")
    sys.exit(1)

# Test 3: Verify display helper functions exist
print("\n✓ Test 3: Verifying display helper functions...")
try:
    helpers = [
        "_display_skill_alignment",
        "_display_experience_alignment",
        "_display_gap_analysis",
        "_display_ats_score"
    ]
    for helper in helpers:
        if hasattr(web_app, helper):
            print(f"  ✅ {helper} function exists")
        else:
            print(f"  ❌ {helper} function NOT found")
            sys.exit(1)
except Exception as e:
    print(f"  ❌ Failed to verify helpers: {e}")
    sys.exit(1)

# Test 4: Verify compare_resume_jd_section function has been updated
print("\n✓ Test 4: Verifying compare_resume_jd_section function...")
try:
    import inspect
    source = inspect.getsource(web_app.compare_resume_jd_section)
    if "align_skills" in source and "align_experience" in source:
        print("  ✅ compare_resume_jd_section contains intelligence function calls")
    else:
        print("  ❌ compare_resume_jd_section doesn't call intelligence functions!")
        sys.exit(1)
except Exception as e:
    print(f"  ❌ Failed to verify compare function: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("✅ ALL TESTS PASSED!")
print("="*60)
print("\nThe intelligence layer has been successfully integrated into the web UI.")
print("The web_app.py now includes:")
print("  • Imports for all 4 intelligence engines")
print("  • Helper functions for formatting intelligence output")
print("  • Integration into compare_resume_jd_section()")
print("\nTo run the Streamlit web UI, use:")
print("  python -m streamlit run app/web_app.py")
