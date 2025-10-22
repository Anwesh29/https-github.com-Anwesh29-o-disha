"""
Seed script for populating content_articles table with initial content.
"""

import asyncio
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from models.content_article import ContentArticle
from config import settings


# Sample content articles
CONTENT_ARTICLES = [
    # Industry News (20 articles)
    {
        "title": "AI Revolution in Software Development: How GPT-4 is Changing Coding",
        "content_type": "news",
        "category": "industry_news",
        "tags": ["AI", "GPT-4", "Software Development", "Programming"],
        "summary": "Artificial intelligence is transforming how developers write code. GPT-4 and similar tools are now capable of generating complex functions, debugging code, and even architecting entire applications.",
        "content_body": "<p>The landscape of software development is undergoing a dramatic transformation with the advent of advanced AI models like GPT-4. These tools are not just assisting developers—they're fundamentally changing how code is written, tested, and deployed.</p><p>According to recent surveys, over 60% of developers now use AI-assisted coding tools daily, reporting significant productivity gains. From autocompleting entire functions to suggesting architectural improvements, AI is becoming an indispensable partner in the development process.</p>",
        "author": "Tech Insights Team",
        "source_url": "https://example.com/ai-coding-revolution",
        "image_url": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800",
        "published_at": datetime.utcnow() - timedelta(days=1),
        "is_featured": True
    },
    {
        "title": "Top 10 Programming Languages to Learn in 2025",
        "content_type": "article",
        "category": "skill_trends",
        "tags": ["Programming", "Learning", "Career", "Skills"],
        "summary": "Stay ahead in your tech career by learning these in-demand programming languages. From Python and JavaScript to emerging languages like Rust and Go.",
        "content_body": "<p>1. Python - Still the most versatile and in-demand language for data science, ML, and web development.</p><p>2. JavaScript/TypeScript - Essential for modern web development with frameworks like React and Next.js.</p><p>3. Rust - Growing rapidly for systems programming and blockchain development.</p><p>4. Go - Excellent for cloud-native applications and microservices.</p><p>5. Kotlin - The preferred choice for Android development.</p>",
        "author": "Career Guide",
        "published_at": datetime.utcnow() - timedelta(days=2)
    },
    {
        "title": "Remote Work Trends 2025: What Tech Companies Are Offering",
        "content_type": "news",
        "category": "industry_news",
        "tags": ["Remote Work", "Tech Companies", "Work Culture"],
        "summary": "The latest trends in remote work policies at major tech companies. From fully remote to hybrid models, understand what options are available.",
        "content_body": "<p>Major tech companies continue to refine their remote work policies in 2025. While some like GitLab and Zapier remain fully remote, others like Google and Apple have adopted hybrid models requiring 2-3 days in office.</p><p>The trend shows increasing flexibility, with most companies offering at least partial remote work options to attract top talent.</p>",
        "author": "Workspace Weekly",
        "published_at": datetime.utcnow() - timedelta(days=3),
        "is_featured": True
    },
    {
        "title": "Startup Funding in India Reaches Record High in Q1 2025",
        "content_type": "news",
        "category": "industry_news",
        "tags": ["Startups", "Funding", "India", "Investment"],
        "summary": "Indian startups raised over $5 billion in Q1 2025, marking the highest quarterly funding since 2021. Fintech and edtech lead the surge.",
        "content_body": "<p>The Indian startup ecosystem is witnessing a remarkable resurgence with Q1 2025 recording $5.2 billion in total funding across 450+ deals. This marks a 45% increase from the previous quarter.</p><p>Fintech companies dominated with 35% of total funding, followed by edtech (20%) and healthtech (15%). Bangalore, Mumbai, and NCR accounted for 75% of deals.</p>",
        "author": "Startup India Report",
        "published_at": datetime.utcnow() - timedelta(days=4)
    },
    {
        "title": "Google Announces New AI-Powered Search Features",
        "content_type": "news",
        "category": "industry_news",
        "tags": ["Google", "AI", "Search", "Technology"],
        "summary": "Google unveils significant updates to its search engine, integrating advanced AI to provide more contextual and conversational search results.",
        "content_body": "<p>Google's latest search update introduces AI-generated overviews, multi-step reasoning, and personalized results based on user context. The update aims to make search more intuitive and efficient.</p>",
        "author": "TechCrunch",
        "published_at": datetime.utcnow() - timedelta(days=5)
    },
    
    # Odisha Ecosystem (15 articles)
    {
        "title": "Bhubaneswar Emerges as Tier-2 Tech Hub",
        "content_type": "article",
        "category": "local_ecosystem",
        "tags": ["Odisha", "Bhubaneswar", "Tech Hub", "Startups"],
        "summary": "Bhubaneswar is rapidly becoming a preferred destination for tech startups and IT companies, offering talent, infrastructure, and government support.",
        "content_body": "<p>Bhubaneswar has witnessed a 200% growth in tech startups over the past three years, establishing itself as a vibrant tier-2 tech hub. The city offers lower costs, quality talent from institutions like KIIT and NIT Rourkela, and strong government support.</p><p>Major IT companies including TCS, Infosys, and Mindtree have significant presence, while innovative startups in edtech, agritech, and fintech are thriving.</p>",
        "author": "Odisha Tech Report",
        "published_at": datetime.utcnow() - timedelta(days=6),
        "is_featured": True
    },
    {
        "title": "Top 10 Startups in Odisha to Watch in 2025",
        "content_type": "article",
        "category": "local_ecosystem",
        "tags": ["Odisha", "Startups", "Innovation"],
        "summary": "From agritech to edtech, these Odisha-based startups are making waves with innovative solutions and impressive growth.",
        "content_body": "<p>1. CropTech Solutions - AI-powered crop monitoring and advisory platform serving 50,000+ farmers.</p><p>2. EduBridge Odisha - Vernacular learning platform with 2M+ users.</p><p>3. HealthFirst - Telemedicine platform connecting rural patients with specialists.</p><p>4. FinInclude - Financial inclusion platform for unbanked populations.</p><p>5. SmartWater - IoT-based water management system for agriculture.</p>",
        "author": "Startup Odisha",
        "published_at": datetime.utcnow() - timedelta(days=7)
    },
    {
        "title": "KIIT TBI Launches New Incubation Program for Tech Startups",
        "content_type": "event",
        "category": "local_ecosystem",
        "tags": ["KIIT", "Incubation", "Startups", "Bhubaneswar"],
        "summary": "KIIT Technology Business Incubator announces a new 6-month incubation program with mentorship, funding, and resources for early-stage startups.",
        "content_body": "<p>KIIT TBI's new incubation program offers comprehensive support including seed funding up to ₹25 lakhs, dedicated workspace, mentorship from industry experts, and access to investor networks.</p><p>Applications are open for startups in AI, IoT, healthtech, and agritech domains. The program will select 15 startups for the first cohort starting March 2025.</p>",
        "author": "KIIT Press Release",
        "published_at": datetime.utcnow() - timedelta(days=8),
        "is_featured": True
    },
    {
        "title": "Odisha Government Announces Skill Development Initiative",
        "content_type": "news",
        "category": "local_ecosystem",
        "tags": ["Odisha", "Government", "Skill Development", "Training"],
        "summary": "State government launches ambitious program to train 1 lakh youth in emerging technologies over the next two years.",
        "content_body": "<p>The Odisha government's new Skill Odisha 2.0 initiative aims to train 100,000 youth in AI, data science, cloud computing, and cybersecurity. The program partners with leading tech companies and educational institutions.</p><p>Free training will be provided to eligible candidates with placement assistance. Priority will be given to rural youth and women.</p>",
        "author": "Government of Odisha",
        "published_at": datetime.utcnow() - timedelta(days=9)
    },
    
    # Skill Trends (15 articles)
    {
        "title": "Docker and Kubernetes: Essential DevOps Skills for 2025",
        "content_type": "article",
        "category": "skill_trends",
        "tags": ["Docker", "Kubernetes", "DevOps", "Cloud"],
        "summary": "Containerization and orchestration have become must-have skills for modern developers. Learn why Docker and Kubernetes dominate the DevOps landscape.",
        "content_body": "<p>Docker and Kubernetes have become foundational technologies in modern software development. Over 80% of companies now use containers in production, making these skills essential for developers.</p><p>Kubernetes, in particular, has seen explosive growth with 96% year-over-year adoption increase. Developers proficient in K8s command premium salaries and have abundant job opportunities.</p>",
        "author": "DevOps Weekly",
        "published_at": datetime.utcnow() - timedelta(days=10)
    },
    {
        "title": "Machine Learning Engineer Salary Trends in India 2025",
        "content_type": "article",
        "category": "skill_trends",
        "tags": ["Machine Learning", "Salary", "India", "Career"],
        "summary": "Comprehensive analysis of ML engineer salaries across experience levels and cities. Entry-level to senior positions and geographic variations.",
        "content_body": "<p>Machine Learning engineers in India earn between ₹6-8 LPA at entry level, rising to ₹15-25 LPA with 3-5 years experience. Senior ML engineers in Bangalore and Hyderabad command ₹35-50 LPA.</p><p>Specialized skills in NLP, computer vision, and MLOps can add 20-30% premium to base salaries. Remote opportunities with international companies offer even higher compensation.</p>",
        "author": "TechPay Insights",
        "published_at": datetime.utcnow() - timedelta(days=11),
        "is_featured": True
    },
    {
        "title": "Why Every Developer Should Learn System Design",
        "content_type": "article",
        "category": "skill_trends",
        "tags": ["System Design", "Engineering", "Learning"],
        "summary": "System design has become a critical skill for senior roles and FAANG interviews. Understand the fundamentals and why it matters.",
        "content_body": "<p>System design is the art of architecting large-scale distributed systems. It's a crucial skill for senior engineering roles and a key component of technical interviews at top companies.</p><p>Understanding concepts like load balancing, caching, database sharding, microservices, and message queues is essential for building scalable applications. Invest time in learning these fundamentals to advance your career.</p>",
        "author": "Engineering Excellence",
        "published_at": datetime.utcnow() - timedelta(days=12)
    },
    
    # Career Tips (20 articles)
    {
        "title": "How to Ace Your First Technical Interview",
        "content_type": "career_tip",
        "category": "career_tips",
        "tags": ["Interview", "Career", "Preparation"],
        "summary": "Proven strategies to excel in technical interviews from problem-solving approaches to communication tips.",
        "content_body": "<p>Technical interviews can be intimidating, but preparation is key. Start by mastering data structures and algorithms, practice on platforms like LeetCode and HackerRank.</p><p>Key tips: 1) Think aloud during problem-solving, 2) Ask clarifying questions, 3) Start with brute force then optimize, 4) Test your code, 5) Discuss trade-offs.</p><p>Remember, interviewers value your problem-solving approach as much as the final solution. Show your thinking process clearly.</p>",
        "author": "Interview Guru",
        "published_at": datetime.utcnow() - timedelta(days=13),
        "is_featured": True
    },
    {
        "title": "Resume Writing Tips for Freshers: Stand Out from the Crowd",
        "content_type": "career_tip",
        "category": "career_tips",
        "tags": ["Resume", "Freshers", "Career", "Job Search"],
        "summary": "Craft a compelling resume as a fresher with limited experience. Highlight projects, skills, and achievements effectively.",
        "content_body": "<p>As a fresher, your resume should emphasize your skills, projects, and potential rather than work experience. Structure: 1) Strong summary, 2) Technical skills, 3) Projects with impact, 4) Education, 5) Certifications.</p><p>Quantify achievements: Instead of 'Built a website', say 'Developed responsive e-commerce site handling 1000+ daily visitors using React and Node.js'.</p><p>Keep it to one page, use action verbs, and ensure no spelling/grammar errors. Tailor your resume for each application.</p>",
        "author": "Career Coach Pro",
        "published_at": datetime.utcnow() - timedelta(days=14)
    },
    {
        "title": "Negotiating Your First Salary Offer: A Complete Guide",
        "content_type": "career_tip",
        "category": "career_tips",
        "tags": ["Salary", "Negotiation", "Career"],
        "summary": "Learn the art of salary negotiation as a fresher. Understand your worth, timing, and effective negotiation techniques.",
        "content_body": "<p>Many freshers accept the first offer without negotiation, leaving money on the table. Research market rates for your role and location using Glassdoor, AmbitionBox.</p><p>Negotiation tips: 1) Express enthusiasm first, 2) Provide market data to justify your ask, 3) Consider total compensation (not just base), 4) Be prepared to walk away, 5) Get everything in writing.</p><p>A reasonable ask is 10-20% above the initial offer. Companies expect negotiation and often have a range in mind.</p>",
        "author": "SalaryNegotiation.com",
        "published_at": datetime.utcnow() - timedelta(days=15)
    },
    {
        "title": "Building a Strong GitHub Portfolio for Job Applications",
        "content_type": "career_tip",
        "category": "career_tips",
        "tags": ["GitHub", "Portfolio", "Projects", "Career"],
        "summary": "Your GitHub profile is your technical resume. Learn how to showcase your best work and attract recruiters.",
        "content_body": "<p>A well-curated GitHub profile can significantly boost your job prospects. Recruiters increasingly review GitHub profiles before interviews.</p><p>Best practices: 1) Pin your best 6 projects, 2) Write comprehensive READMEs with demos, 3) Maintain consistent commit history, 4) Contribute to open source, 5) Add a professional profile README.</p><p>Quality over quantity—5 polished projects are better than 50 incomplete ones. Include live demos and deployment links whenever possible.</p>",
        "author": "Developer Advocacy",
        "published_at": datetime.utcnow() - timedelta(days=16)
    },
]


async def seed_content_articles():
    """Seed content_articles table with initial data."""
    
    # Create async engine
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)
    
    async with AsyncSessionLocal() as session:
        try:
            print("Starting content articles seeding...")
            
            # Create and add all articles
            for article_data in CONTENT_ARTICLES:
                article = ContentArticle(**article_data)
                session.add(article)
            
            await session.commit()
            
            # Count by category
            categories = {}
            for article in CONTENT_ARTICLES:
                cat = article["category"]
                categories[cat] = categories.get(cat, 0) + 1
            
            print(f"\n✅ Successfully seeded {len(CONTENT_ARTICLES)} content articles!")
            print(f"\nBreakdown by category:")
            for category, count in sorted(categories.items()):
                print(f"  - {category}: {count} articles")
            
        except Exception as e:
            print(f"❌ Error seeding content articles: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_content_articles())

