import os
import asyncio
from agents import Runner
from dotenv import load_dotenv
from company_lookup import get_company_ticker, get_company_sector
from analysts import (
    alex_tech_analyst,
    beatrice_energy_analyst,
    charlie_consumer_discretionary_analyst,
    diana_financials_analyst,
    edward_healthcare_analyst,
    grace_communication_services_analyst,
    hannah_consumer_defensive_analyst,
    ian_materials_analyst,
    julia_industrials_analyst,
    kevin_utilities_analyst,
    laura_real_estate_analyst,
    fiona_general_equity_analyst,
    query_decomposer,
    sector_comparison_agent,
    cio_agent,
    get_sector_analyst,
)

from datetime import datetime
import unicodedata


# Load environment variables
load_dotenv()
# The SDK automatically uses the OPENAI_API_KEY from the environment

# Agents and helpers are imported from analysts.py

# --- Step 5: Small, testable helper functions ---

def parse_companies_from_decomposition(decomposition_text: str) -> list:
    """Extract company names from a decomposition string like 'Apple → Analyst, ...'."""
    companies: list[str] = []
    assignments = decomposition_text.split(",")
    for assignment in assignments:
        assignment = assignment.strip()
        if "→" in assignment:
            company = assignment.split("→")[0].strip()
            if company:
                companies.append(company)
    return companies


def build_enhanced_decomposition(companies: list[str]) -> tuple[str, list[str]]:
    """Create an enhanced decomposition string and printable lines with sectors.

    Returns (enhanced_decomposition_text, printable_lines)
    """
    printable_lines: list[str] = []
    enhanced_pairs: list[tuple[str, str]] = []  # (company, analyst)

    for company in companies:
        sector = get_company_sector(company)
        analyst = get_sector_analyst(sector)
        printable_lines.append(f"📊 {company}: {sector} → {analyst}")
        enhanced_pairs.append((company, analyst))

    enhanced_text = ", ".join([f"{company} → {analyst}" for company, analyst in enhanced_pairs])
    return enhanced_text, printable_lines


def categorize_companies(enhanced_decomposition_text: str) -> dict:
    """Parse the enhanced decomposition into sector-specific company lists."""
    categories = {
        "tech": [],
        "energy": [],
        "consumer_discretionary": [],
        "financials": [],
        "healthcare": [],
        "communication_services": [],
        "consumer_defensive": [],
        "materials": [],
        "industrials": [],
        "utilities": [],
        "real_estate": [],
        "general": [],
    }

    assignments = enhanced_decomposition_text.split(",")
    for assignment in assignments:
        assignment = assignment.strip()
        if "→ Alex_Tech_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["tech"].append(company)
        elif "→ Beatrice_Energy_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["energy"].append(company)
        elif "→ Charlie_Consumer_Discretionary_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["consumer_discretionary"].append(company)
        elif "→ Diana_Financials_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["financials"].append(company)
        elif "→ Edward_Healthcare_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["healthcare"].append(company)
        elif "→ Grace_Communication_Services_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["communication_services"].append(company)
        elif "→ Hannah_Consumer_Defensive_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["consumer_defensive"].append(company)
        elif "→ Ian_Materials_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["materials"].append(company)
        elif "→ Julia_Industrials_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["industrials"].append(company)
        elif "→ Kevin_Utilities_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["utilities"].append(company)
        elif "→ Laura_Real_Estate_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["real_estate"].append(company)
        elif "→ Fiona_General_Equity_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["general"].append(company)

    return categories


async def run_specialist_analyses(categories: dict) -> list[str]:
    """Run specialist analyses per category and return labeled section strings."""
    all_analyses: list[str] = []

    if categories.get("tech"):
        print(f"💻 Analyzing technology companies: {', '.join(categories['tech'])}")
        tech_query = f"Analyze these technology companies: {', '.join(categories['tech'])}"
        tech_result = await Runner.run(alex_tech_analyst, tech_query)
        all_analyses.append(f"## Technology Sector Analysis\n\n{tech_result.final_output}")

    if categories.get("energy"):
        print(f"⛽ Analyzing energy companies: {', '.join(categories['energy'])}")
        energy_query = f"Analyze these energy companies: {', '.join(categories['energy'])}"
        energy_result = await Runner.run(beatrice_energy_analyst, energy_query)
        all_analyses.append(f"## Energy Sector Analysis\n\n{energy_result.final_output}")

    if categories.get("consumer_discretionary"):
        print(f"🚗 Analyzing consumer discretionary companies: {', '.join(categories['consumer_discretionary'])}")
        cd_query = f"Analyze these consumer discretionary companies: {', '.join(categories['consumer_discretionary'])}"
        cd_result = await Runner.run(charlie_consumer_discretionary_analyst, cd_query)
        all_analyses.append(f"## Consumer Discretionary Sector Analysis\n\n{cd_result.final_output}")

    if categories.get("financials"):
        print(f"🏦 Analyzing financial companies: {', '.join(categories['financials'])}")
        fin_query = f"Analyze these financial companies: {', '.join(categories['financials'])}"
        fin_result = await Runner.run(diana_financials_analyst, fin_query)
        all_analyses.append(f"## Financials Sector Analysis\n\n{fin_result.final_output}")

    if categories.get("healthcare"):
        print(f"🏥 Analyzing healthcare companies: {', '.join(categories['healthcare'])}")
        health_query = f"Analyze these healthcare companies: {', '.join(categories['healthcare'])}"
        health_result = await Runner.run(edward_healthcare_analyst, health_query)
        all_analyses.append(f"## Healthcare Sector Analysis\n\n{health_result.final_output}")

    if categories.get("general"):
        print(f"📊 Analyzing general equity companies: {', '.join(categories['general'])}")
        gen_query = f"Analyze these companies: {', '.join(categories['general'])}"
        gen_result = await Runner.run(fiona_general_equity_analyst, gen_query)
        all_analyses.append(f"## General Equity Analysis\n\n{gen_result.final_output}")

    if categories.get("communication_services"):
        print(f"📡 Analyzing communication services companies: {', '.join(categories['communication_services'])}")
        comms_query = f"Analyze these communication services companies: {', '.join(categories['communication_services'])}"
        comms_result = await Runner.run(grace_communication_services_analyst, comms_query)
        all_analyses.append(f"## Communication Services Sector Analysis\n\n{comms_result.final_output}")

    if categories.get("consumer_defensive"):
        print(f"🛒 Analyzing consumer defensive companies: {', '.join(categories['consumer_defensive'])}")
        cd_query = f"Analyze these consumer defensive companies: {', '.join(categories['consumer_defensive'])}"
        cd_result = await Runner.run(hannah_consumer_defensive_analyst, cd_query)
        all_analyses.append(f"## Consumer Defensive Sector Analysis\n\n{cd_result.final_output}")

    if categories.get("materials"):
        print(f"⛏️ Analyzing materials companies: {', '.join(categories['materials'])}")
        mat_query = f"Analyze these materials companies: {', '.join(categories['materials'])}"
        mat_result = await Runner.run(ian_materials_analyst, mat_query)
        all_analyses.append(f"## Materials Sector Analysis\n\n{mat_result.final_output}")

    if categories.get("industrials"):
        print(f"🏗️ Analyzing industrials companies: {', '.join(categories['industrials'])}")
        ind_query = f"Analyze these industrials companies: {', '.join(categories['industrials'])}"
        ind_result = await Runner.run(julia_industrials_analyst, ind_query)
        all_analyses.append(f"## Industrials Sector Analysis\n\n{ind_result.final_output}")

    if categories.get("utilities"):
        print(f"⚡ Analyzing utilities companies: {', '.join(categories['utilities'])}")
        utl_query = f"Analyze these utilities companies: {', '.join(categories['utilities'])}"
        utl_result = await Runner.run(kevin_utilities_analyst, utl_query)
        all_analyses.append(f"## Utilities Sector Analysis\n\n{utl_result.final_output}")

    if categories.get("real_estate"):
        print(f"🏢 Analyzing real estate companies: {', '.join(categories['real_estate'])}")
        re_query = f"Analyze these real estate companies: {', '.join(categories['real_estate'])}"
        re_result = await Runner.run(laura_real_estate_analyst, re_query)
        all_analyses.append(f"## Real Estate Sector Analysis\n\n{re_result.final_output}")

    return all_analyses


async def maybe_generate_sector_comparison(all_analyses: list[str]) -> str | None:
    """If there are multiple analyses, generate a sector comparison and return the section string."""
    if len(all_analyses) <= 1:
        return None

    combined_analyses = "\n\n".join(all_analyses)
    comparison_query = (
        """
        Based on the following sector analyses, provide investment guidance on which sectors to focus on:
        
        {combined}
        
        Please provide:
        1. Sector strength comparison
        2. Key investment themes
        3. Risk factors to watch
        4. Recommended sector focus
        5. Market timing considerations
        """
    ).replace("{combined}", combined_analyses)

    comparison_result = await Runner.run(sector_comparison_agent, comparison_query)
    return f"## Investment Guidance & Sector Comparison\n\n{comparison_result.final_output}"


def assemble_final_report(sections: list[str]) -> str:
    """Join labeled sections with clear separators into a final report string."""
    if not sections:
        return "No analysis available."
    return "\n\n---\n\n".join(sections)


async def run_intelligent_analysis(user_query):
    """Run the multi-agent analysis system end-to-end using small helper functions."""
    print(f"🔍 Running Intelligent Analysis for: '{user_query}'")
    print()

    # Step 1: Decompose the query
    print("🧠 CIO Agent coordinating the analysis workflow...")
    print()
    print("📋 Step 1: Decomposing query with real-time sector lookup...")

    decomposition_result = await Runner.run(cio_agent, user_query)
    initial_decomposition = str(decomposition_result.final_output)

    companies = parse_companies_from_decomposition(initial_decomposition)
    enhanced_decomposition_text, printable_lines = build_enhanced_decomposition(companies)
    for line in printable_lines:
        print(line)
    print(f"Enhanced decomposition: {enhanced_decomposition_text}")

    # Step 2: Targeted specialist analyses
    print("\n🎯 Step 2: Making targeted specialist analyses...")
    categories = categorize_companies(enhanced_decomposition_text)
    all_analyses = await run_specialist_analyses(categories)

    # Step 3: Sector comparison and investment guidance
    print("\n🎯 Step 3: Generating sector comparison and investment guidance...")
    comparison_section = await maybe_generate_sector_comparison(all_analyses)
    if comparison_section:
        all_analyses.append(comparison_section)

    # Final report
    final_report = assemble_final_report(all_analyses)
    return final_report


def write_analysis_markdown(report_text: str, output_dir: str = ".") -> str:
    """Write the final report to a Markdown file and return the path."""
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"analysis-report-{timestamp}.md"
    out_path = os.path.join(output_dir, filename)

    # Normalize to NFC and ensure consistent newlines
    safe_text = unicodedata.normalize("NFC", report_text).replace("\r\n", "\n").replace("\r", "\n")

    with open(out_path, "w", encoding="utf-8") as f:
        # Simple title and body
        f.write("# Comprehensive Analysis Report\n\n")
        f.write(safe_text)
        f.write("\n")
    return out_path


def main():
    """
    Main function to run the interactive analysis system.
    """
    print("🏦 Welcome to the Multi-Agent Financial Analysis System")
    print("=" * 60)
    print("Ask about any companies across different sectors!")
    print("Examples:")
    print("- 'Analyze Apple, Microsoft, and Google' (Technology)")
    print("- 'What's the outlook for ExxonMobil, Chevron, and Shell?' (Energy)")
    print("- 'Compare Ford, Tesla, and Toyota' (Consumer Discretionary - Automotive)")
    print("- 'Analyze JPMorgan, Bank of America, and Wells Fargo' (Financials)")
    print("- 'What about Pfizer, Johnson & Johnson, and Merck?' (Healthcare)")
    print("- 'I want to know about Ford, Tesla, Toyota, IBM and Meta' (Multi-sector)")
    print("=" * 60)
    print()
    
    while True:
        user_input = input("💬 Enter your analysis request (or 'quit' to exit): ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not user_input:
            print("❌ Please enter a valid analysis request.")
            continue
        
        print(f"\n🔍 Processing: '{user_input}'")
        print()
        
        try:
            # Run the intelligent analysis
            result = asyncio.run(run_intelligent_analysis(user_input))
            
            print("=" * 60)
            print("📊 COMPREHENSIVE ANALYSIS REPORT")
            print("=" * 60)
            print()
            print(result)
            print("=" * 60)

            # Write Markdown
            try:
                md_path = write_analysis_markdown(result)
                print(f"💾 Saved Markdown: {md_path}")
            except Exception as md_err:
                print(f"⚠️ Failed to save Markdown: {md_err}")
            print()
            
        except Exception as e:
            print(f"❌ Error during analysis: {e}")
            print("Please try again with a different query.")
            print()

if __name__ == "__main__":
    main()
