#!/usr/bin/env python
"""Quick start script for LLM resume analysis."""

import os
import sys
from pathlib import Path

from app.intelligence.resume_analysis_service import ResumeAnalysisService


def main():
    """Run a quick LLM analysis example."""
    print("=" * 60)
    print("LLM Resume Analysis - Quick Start")
    print("=" * 60)

    # Check for API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("\n⚠️  ANTHROPIC_API_KEY not found in environment variables.")
        print("Please set it before running this script:")
        print("  export ANTHROPIC_API_KEY='your-api-key'")
        print("\nGet your API key at: https://console.anthropic.com/settings/keys")
        return 1

    print("\n✅ API key found")

    # Use sample files
    resume_path = "samples/resume_mid_level_engineer.txt"
    jd_path = "samples/jd_senior_ml_engineer.txt"

    if not Path(resume_path).exists():
        print(f"\n❌ Resume file not found: {resume_path}")
        print("Available samples:")
        for f in Path("samples").glob("*.txt"):
            print(f"  - {f.name}")
        return 1

    if not Path(jd_path).exists():
        print(f"\n❌ JD file not found: {jd_path}")
        return 1

    print(f"\n📄 Resume: {resume_path}")
    print(f"📋 Job Description: {jd_path}")

    # Initialize service
    print("\n🔄 Initializing analysis service...")
    try:
        service = ResumeAnalysisService(api_key=api_key)
    except Exception as e:
        print(f"❌ Failed to initialize service: {e}")
        return 1

    # Perform analysis
    print("\n🔍 Performing resume analysis...")
    try:
        result = service.analyze_resume_against_jd(
            resume_path=resume_path,
            jd_path=jd_path,
            include_llm_recommendations=True,
        )
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Display results
    print("\n✅ Analysis complete!")

    # ATS Score
    ats_analysis = result.get("ats_analysis", {})
    ats_score = ats_analysis.get("ats_score", 0)
    print(f"\n📊 ATS Score: {ats_score:.1%}")

    # Component scores
    components = ats_analysis.get("components", {})
    print("\n📈 Component Breakdown:")
    for name, score in components.items():
        bar = "█" * int(score * 20) + "░" * (20 - int(score * 20))
        print(f"  {name:15} {bar} {score:.1%}")

    # Quick tips
    quick_tips = result.get("quick_tips", [])
    if quick_tips:
        print("\n💡 Quick Tips:")
        for i, tip in enumerate(quick_tips, 1):
            print(f"  {i}. {tip}")

    # LLM Recommendations
    if "llm_recommendations" in result:
        recommendations = result["llm_recommendations"]

        print("\n🎯 LLM Recommendations:")
        print(f"Summary: {recommendations.get('summary', 'N/A')}")

        # Top priority
        print(f"\n⭐ Top Priority: {recommendations.get('top_priority_action', 'N/A')}")
        print(f"Est. Time: {recommendations.get('estimated_time_to_implement', 'N/A')}")

        # Projected score
        projected = recommendations.get("projected_score_after_fixes", 0)
        print(f"\n🚀 Projected Score After Fixes: {projected:.1%} (+{projected - ats_score:.1%})")

        # Bullet improvements
        bullets = recommendations.get("bullet_improvements", [])
        if bullets:
            print(f"\n📝 Bullet Improvements ({len(bullets)} bullets to rewrite):")
            for i, improvement in enumerate(bullets[:3], 1):
                print(f"\n  #{i}")
                print(f"  Original: {improvement.get('original_bullet', 'N/A')[:60]}...")
                print(f"  Improved: {improvement.get('improved_bullet', 'N/A')[:60]}...")
                print(f"  Lift: +{improvement.get('estimated_score_lift', 0):.1%}")

        # Skills to add
        skills = recommendations.get("skill_suggestions", [])
        if skills:
            print(f"\n🎓 Skills to Add ({len(skills)} suggestions):")
            for i, skill in enumerate(skills[:3], 1):
                importance = skill.get("importance_level", "").upper()
                print(f"  {i}. {skill.get('skill_name', 'N/A')} ({importance})")
                print(f"     → {skill.get('suggested_proof', 'N/A')[:50]}...")

        # Coverage gaps
        gaps = recommendations.get("gap_explanations", [])
        if gaps:
            print(f"\n🔍 Coverage Gaps ({len(gaps)} gaps):")
            for i, gap in enumerate(gaps[:3], 1):
                critical = "🚨 CRITICAL" if gap.get("is_critical") else "⚠️  Moderate"
                print(f"  {i}. {gap.get('responsibility_area', 'N/A')} {critical}")
                print(f"     → {gap.get('how_to_close', 'N/A')[:50]}...")

    else:
        print("\n⚠️  No LLM recommendations available.")

    # Save results
    print("\n" + "=" * 60)
    print("💾 Results Summary:")
    print(f"  ATS Score: {ats_score:.1%}")
    if "llm_recommendations" in result:
        projected = result["llm_recommendations"].get("projected_score_after_fixes", 0)
        print(f"  Projected: {projected:.1%} (+{projected - ats_score:.1%})")
    print("\nFull results saved to: analysis_results.json")
    print("=" * 60)

    # Save to file
    import json
    output_file = Path("analysis_results.json")
    with open(output_file, "w") as f:
        # Convert result to JSON-serializable format
        def json_serializer(obj):
            if hasattr(obj, "__dict__"):
                return obj.__dict__
            return str(obj)

        json.dump(result, f, indent=2, default=json_serializer)

    print(f"\n✅ Analysis saved to {output_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
