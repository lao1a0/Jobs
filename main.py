#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLI entrypoint for LLM-based resume matching.
"""

import sys
import json
import argparse
from pathlib import Path

src_path = str(Path(__file__).parent / "src")
sys.path.insert(0, src_path)

from src.utils.logger import setup_logger
from src.core.llm_resume_matcher import LLMResumeMatcher


def main() -> int:
    parser = argparse.ArgumentParser(
        description="LLM resume matcher CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --resume path/to/resume.pdf
  python main.py --resume path/to/resume.pdf --top-k 10
  python main.py --resume path/to/resume.pdf --category tech --output results.json
        """,
    )

    parser.add_argument(
        "--resume",
        "-r",
        type=str,
        required=True,
        help="Resume PDF file path",
    )
    parser.add_argument(
        "--top-k",
        "-k",
        type=int,
        default=5,
        help="Number of results to return (default: 5)",
    )
    parser.add_argument(
        "--category",
        "-c",
        type=str,
        default="tech",
        help="Job category (default: tech)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        help="Output JSON file path",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4o-mini",
        help="LLM model name (default: gpt-4o-mini)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Verbose output",
    )

    args = parser.parse_args()
    log_level = "DEBUG" if args.verbose else "INFO"
    logger = setup_logger(
        name="llm_resume_matcher",
        log_level=log_level,
        console_output=True,
    )

    logger.info("=" * 60)
    logger.info("LLM Resume Matcher")
    logger.info("=" * 60)

    try:
        resume_path = Path(args.resume)
        if not resume_path.exists():
            logger.error(f"Resume file not found: {resume_path}")
            return 1
        if resume_path.suffix.lower() != ".pdf":
            logger.error(f"Only PDF resumes are supported: {resume_path}")
            return 1

        logger.info("Initializing LLM resume matcher...")
        matcher = LLMResumeMatcher(model_name=args.model)

        logger.info(f"Matching resume: {resume_path}")
        logger.info(f"Category: {args.category}")
        logger.info(f"Top K: {args.top_k}")

        results = matcher.match_resume(
            str(resume_path),
            category=args.category,
            top_k=args.top_k,
        )

        if not results:
            logger.warning("No matching jobs found.")
            return 0

        logger.info("\n" + "=" * 60)
        logger.info("Match Results")
        logger.info("=" * 60)

        for i, result in enumerate(results, 1):
            logger.info(f"\n[{i}] {result.job_title} - {result.company}")
            logger.info(f"Location: {result.location}")
            logger.info(f"Salary: {result.salary}")
            logger.info(f"Score: {result.match_score:.1f}/100")
            logger.info(f"Skills: {', '.join(result.skill_matches[:5])}")
            logger.info("Reasons:")
            for reason in result.match_reasons[:3]:
                logger.info(f"  - {reason}")
            logger.info("-" * 60)

        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_data = []
            for result in results:
                output_data.append(
                    {
                        "job_id": result.job_id,
                        "job_title": result.job_title,
                        "company": result.company,
                        "match_score": result.match_score,
                        "match_reasons": result.match_reasons,
                        "skill_matches": result.skill_matches,
                        "location": result.location,
                        "salary": result.salary,
                        "confidence": result.confidence,
                        "created_at": result.created_at,
                    }
                )
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            logger.info(f"\nResults saved to: {output_path}")

        logger.info("\nMatching complete.")
        return 0
    except KeyboardInterrupt:
        logger.info("\nInterrupted by user.")
        return 1
    except Exception as exc:
        logger.error(f"Error: {exc}")
        if args.verbose:
            import traceback

            logger.error(traceback.format_exc())
        return 1


if __name__ == "__main__":
    sys.exit(main())
