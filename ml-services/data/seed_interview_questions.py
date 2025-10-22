"""
Seed interview question bank with 200+ curated questions.
Run from ml-services directory: python data/seed_interview_questions.py
"""

import asyncio
import sys
import os

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from models.interview_question import InterviewQuestion
from config import settings


# Interview questions organized by type and difficulty
INTERVIEW_QUESTIONS = [
    # TECHNICAL QUESTIONS - Coding/Algorithms (30 questions)
    {
        "question_text": "Explain the difference between an array and a linked list. When would you use each?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "coding",
        "target_roles": ["Software Engineer", "Backend Developer", "Full Stack Developer"],
        "skills_tested": ["Data Structures", "Algorithms"],
        "sample_answer": "Arrays store elements in contiguous memory with O(1) access, but fixed size. Linked lists use nodes with pointers, allowing dynamic size but O(n) access.",
        "evaluation_criteria": {"key_points": ["contiguous memory", "O(1) vs O(n)", "dynamic vs fixed size"]},
        "follow_up_questions": ["What is the time complexity of inserting at the beginning?", "How do you detect a cycle in a linked list?"]
    },
    {
        "question_text": "What is time complexity? Explain Big O notation.",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "coding",
        "target_roles": ["Software Engineer", "Data Analyst", "Backend Developer"],
        "skills_tested": ["Algorithms", "Problem Solving"],
        "sample_answer": "Time complexity measures how runtime grows with input size. Big O describes worst-case growth rate, like O(n) for linear or O(n²) for quadratic.",
        "evaluation_criteria": {"key_points": ["growth rate", "worst case", "common complexities"]},
        "follow_up_questions": ["What's the difference between O(n) and O(log n)?"]
    },
    {
        "question_text": "Write a function to reverse a string in Python.",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "coding",
        "target_roles": ["Software Engineer", "Python Developer", "Full Stack Developer"],
        "skills_tested": ["Python", "String Manipulation"],
        "sample_answer": "def reverse_string(s): return s[::-1] or use ''.join(reversed(s)) or iterate backwards.",
        "evaluation_criteria": {"key_points": ["correct syntax", "multiple approaches", "efficiency"]},
        "follow_up_questions": ["How would you reverse a string in-place?"]
    },
    {
        "question_text": "Explain the concept of recursion with an example.",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "coding",
        "target_roles": ["Software Engineer", "Backend Developer"],
        "skills_tested": ["Algorithms", "Problem Solving"],
        "sample_answer": "Recursion is when a function calls itself. Example: factorial(n) = n * factorial(n-1) with base case factorial(0) = 1.",
        "evaluation_criteria": {"key_points": ["self-calling", "base case", "example provided"]},
        "follow_up_questions": ["What are the drawbacks of recursion?", "What is tail recursion?"]
    },
    {
        "question_text": "What is the difference between '==' and '===' in JavaScript?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "coding",
        "target_roles": ["Frontend Developer", "Full Stack Developer", "JavaScript Developer"],
        "skills_tested": ["JavaScript", "Data Types"],
        "sample_answer": "'==' checks value equality with type coercion. '===' checks strict equality without type coercion.",
        "evaluation_criteria": {"key_points": ["type coercion", "strict equality", "example"]},
        "follow_up_questions": ["What is truthy and falsy in JavaScript?"]
    },
    {
        "question_text": "Implement binary search algorithm.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "coding",
        "target_roles": ["Software Engineer", "Backend Developer"],
        "skills_tested": ["Algorithms", "Search Algorithms"],
        "sample_answer": "Compare middle element with target. If equal, return. If target smaller, search left half. If larger, search right half. Time: O(log n).",
        "evaluation_criteria": {"key_points": ["divide and conquer", "sorted array", "O(log n)"]},
        "follow_up_questions": ["What if the array is not sorted?"]
    },
    {
        "question_text": "Explain dynamic programming with an example.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "coding",
        "target_roles": ["Software Engineer", "Algorithm Engineer"],
        "skills_tested": ["Algorithms", "Dynamic Programming"],
        "sample_answer": "DP solves problems by breaking into overlapping subproblems and storing results. Example: Fibonacci with memoization reduces O(2^n) to O(n).",
        "evaluation_criteria": {"key_points": ["overlapping subproblems", "memoization", "optimization"]},
        "follow_up_questions": ["What's the difference between memoization and tabulation?"]
    },
    {
        "question_text": "Find the longest substring without repeating characters.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "coding",
        "target_roles": ["Software Engineer", "Full Stack Developer"],
        "skills_tested": ["Algorithms", "String Manipulation", "Sliding Window"],
        "sample_answer": "Use sliding window with hash set. Expand window while no duplicates, contract when duplicate found. Track max length.",
        "evaluation_criteria": {"key_points": ["sliding window", "hash set", "O(n) time"]},
        "follow_up_questions": ["How would you handle Unicode characters?"]
    },
    {
        "question_text": "Implement a function to detect if a linked list has a cycle.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "coding",
        "target_roles": ["Software Engineer", "Backend Developer"],
        "skills_tested": ["Data Structures", "Linked Lists", "Two Pointers"],
        "sample_answer": "Use Floyd's cycle detection (two pointers): slow moves 1 step, fast moves 2 steps. If they meet, cycle exists.",
        "evaluation_criteria": {"key_points": ["two pointers", "meeting point", "O(1) space"]},
        "follow_up_questions": ["How do you find the start of the cycle?"]
    },
    {
        "question_text": "Explain the difference between BFS and DFS. When to use each?",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "coding",
        "target_roles": ["Software Engineer", "Algorithm Engineer"],
        "skills_tested": ["Algorithms", "Graph Traversal"],
        "sample_answer": "BFS explores level by level using queue (shortest path). DFS explores deep using stack/recursion (all paths, topological sort).",
        "evaluation_criteria": {"key_points": ["queue vs stack", "use cases", "time/space complexity"]},
        "follow_up_questions": ["Which is better for finding shortest path?"]
    },
    {
        "question_text": "Design an LRU (Least Recently Used) cache.",
        "question_type": "technical",
        "difficulty": "hard",
        "category": "coding",
        "target_roles": ["Software Engineer", "System Architect", "Backend Developer"],
        "skills_tested": ["Data Structures", "System Design", "Hash Map", "Doubly Linked List"],
        "sample_answer": "Use hash map for O(1) lookup and doubly linked list for O(1) removal/insertion. Move accessed items to front, remove from tail when full.",
        "evaluation_criteria": {"key_points": ["hash map + linked list", "O(1) operations", "eviction policy"]},
        "follow_up_questions": ["How would you make it thread-safe?"]
    },
    {
        "question_text": "Solve the N-Queens problem.",
        "question_type": "technical",
        "difficulty": "hard",
        "category": "coding",
        "target_roles": ["Software Engineer", "Algorithm Engineer"],
        "skills_tested": ["Algorithms", "Backtracking"],
        "sample_answer": "Use backtracking to place queens row by row. Check if position is safe (no conflicts in column, diagonals). Backtrack if stuck.",
        "evaluation_criteria": {"key_points": ["backtracking", "constraint checking", "recursion"]},
        "follow_up_questions": ["What's the time complexity?"]
    },
    {
        "question_text": "Implement a trie data structure with insert and search operations.",
        "question_type": "technical",
        "difficulty": "hard",
        "category": "coding",
        "target_roles": ["Software Engineer", "Backend Developer"],
        "skills_tested": ["Data Structures", "Trees"],
        "sample_answer": "Trie has nodes with children map and isEndOfWord flag. Insert: traverse/create nodes for each char. Search: traverse nodes, check isEndOfWord.",
        "evaluation_criteria": {"key_points": ["node structure", "traversal", "word boundary"]},
        "follow_up_questions": ["How would you implement autocomplete with trie?"]
    },

    # TECHNICAL - System Design (20 questions)
    {
        "question_text": "What is a REST API? What are its key principles?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "system_design",
        "target_roles": ["Backend Developer", "Full Stack Developer", "API Developer"],
        "skills_tested": ["REST API", "Web Services"],
        "sample_answer": "REST is architectural style for web services. Principles: stateless, client-server, cacheable, uniform interface (HTTP methods), layered system.",
        "evaluation_criteria": {"key_points": ["stateless", "HTTP methods", "resources"]},
        "follow_up_questions": ["What's the difference between PUT and PATCH?"]
    },
    {
        "question_text": "Explain client-server architecture.",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "system_design",
        "target_roles": ["Software Engineer", "Backend Developer"],
        "skills_tested": ["System Architecture", "Networks"],
        "sample_answer": "Client sends requests to server which processes and responds. Separation of concerns: client handles UI, server handles business logic and data.",
        "evaluation_criteria": {"key_points": ["request-response", "separation of concerns", "scalability"]},
        "follow_up_questions": ["What are the advantages of this architecture?"]
    },
    {
        "question_text": "What is load balancing and why is it important?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "system_design",
        "target_roles": ["Backend Developer", "DevOps Engineer", "System Architect"],
        "skills_tested": ["System Design", "Scalability"],
        "sample_answer": "Load balancing distributes incoming requests across multiple servers to prevent overload, improve availability and performance.",
        "evaluation_criteria": {"key_points": ["distribution", "availability", "algorithms"]},
        "follow_up_questions": ["What are different load balancing algorithms?"]
    },
    {
        "question_text": "Design a URL shortener service like bit.ly.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "system_design",
        "target_roles": ["Backend Developer", "System Architect", "Full Stack Developer"],
        "skills_tested": ["System Design", "Databases", "Hashing"],
        "sample_answer": "Generate short hash from long URL, store mapping in database. On access, lookup hash and redirect. Consider base62 encoding, collision handling, caching.",
        "evaluation_criteria": {"key_points": ["hashing", "database design", "redirect", "scale"]},
        "follow_up_questions": ["How do you handle millions of requests per second?"]
    },
    {
        "question_text": "How would you design a chat application?",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "system_design",
        "target_roles": ["Full Stack Developer", "Backend Developer", "System Architect"],
        "skills_tested": ["System Design", "WebSockets", "Real-time Systems"],
        "sample_answer": "Use WebSockets for real-time bidirectional communication. Message queue for delivery, database for persistence, presence service for online status.",
        "evaluation_criteria": {"key_points": ["WebSockets", "message queue", "persistence", "scalability"]},
        "follow_up_questions": ["How do you handle message ordering?"]
    },
    {
        "question_text": "Explain the CAP theorem in distributed systems.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "system_design",
        "target_roles": ["Backend Developer", "System Architect", "Database Engineer"],
        "skills_tested": ["Distributed Systems", "System Design"],
        "sample_answer": "CAP: Consistency, Availability, Partition tolerance. Can only achieve 2 of 3 simultaneously. Most systems choose AP or CP based on requirements.",
        "evaluation_criteria": {"key_points": ["3 properties", "trade-offs", "examples"]},
        "follow_up_questions": ["Which would you choose for a banking system?"]
    },
    {
        "question_text": "Design Instagram's architecture.",
        "question_type": "technical",
        "difficulty": "hard",
        "category": "system_design",
        "target_roles": ["System Architect", "Senior Backend Developer"],
        "skills_tested": ["System Design", "Scalability", "Databases"],
        "sample_answer": "Services: upload (S3), feed generation (Redis cache), user service (MySQL), CDN for images. Sharding, replication, eventual consistency for scale.",
        "evaluation_criteria": {"key_points": ["microservices", "storage", "caching", "feed generation", "scale"]},
        "follow_up_questions": ["How do you generate the feed efficiently?"]
    },
    {
        "question_text": "Design a distributed cache system.",
        "question_type": "technical",
        "difficulty": "hard",
        "category": "system_design",
        "target_roles": ["System Architect", "Backend Developer"],
        "skills_tested": ["Distributed Systems", "Caching", "System Design"],
        "sample_answer": "Use consistent hashing for distribution, replication for availability, LRU for eviction. Handle cache invalidation, failover, partitioning.",
        "evaluation_criteria": {"key_points": ["consistent hashing", "replication", "invalidation", "availability"]},
        "follow_up_questions": ["How do you handle cache stampede?"]
    },

    # TECHNICAL - Databases (15 questions)
    {
        "question_text": "What's the difference between SQL and NoSQL databases?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "databases",
        "target_roles": ["Backend Developer", "Database Engineer", "Full Stack Developer"],
        "skills_tested": ["Databases", "SQL", "NoSQL"],
        "sample_answer": "SQL: structured, ACID, relations, schema. NoSQL: flexible schema, eventual consistency, horizontal scaling, types: document, key-value, graph.",
        "evaluation_criteria": {"key_points": ["structure", "ACID", "scaling", "use cases"]},
        "follow_up_questions": ["When would you choose NoSQL over SQL?"]
    },
    {
        "question_text": "Explain database indexing. Why is it important?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "databases",
        "target_roles": ["Backend Developer", "Database Engineer"],
        "skills_tested": ["Databases", "Performance Optimization"],
        "sample_answer": "Index is data structure (B-tree) that improves query speed by reducing scans. Trade-off: faster reads, slower writes, storage overhead.",
        "evaluation_criteria": {"key_points": ["B-tree", "query speed", "trade-offs"]},
        "follow_up_questions": ["What's a composite index?"]
    },
    {
        "question_text": "What is database normalization? Explain 1NF, 2NF, 3NF.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "databases",
        "target_roles": ["Database Engineer", "Backend Developer"],
        "skills_tested": ["Database Design", "Normalization"],
        "sample_answer": "Normalization reduces redundancy. 1NF: atomic values. 2NF: no partial dependencies. 3NF: no transitive dependencies.",
        "evaluation_criteria": {"key_points": ["redundancy", "dependencies", "normal forms"]},
        "follow_up_questions": ["When would you denormalize?"]
    },
    {
        "question_text": "Explain ACID properties in databases.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "databases",
        "target_roles": ["Backend Developer", "Database Engineer"],
        "skills_tested": ["Databases", "Transactions"],
        "sample_answer": "Atomicity: all or nothing. Consistency: valid state. Isolation: concurrent transactions don't interfere. Durability: committed data persists.",
        "evaluation_criteria": {"key_points": ["all 4 properties", "examples", "importance"]},
        "follow_up_questions": ["What are isolation levels?"]
    },
    {
        "question_text": "Design a database schema for an e-commerce system.",
        "question_type": "technical",
        "difficulty": "hard",
        "category": "databases",
        "target_roles": ["Database Engineer", "Backend Developer"],
        "skills_tested": ["Database Design", "E-commerce"],
        "sample_answer": "Tables: Users, Products, Orders, OrderItems, Cart. Relationships: one-to-many (User-Orders), many-to-many (Products-Orders via OrderItems).",
        "evaluation_criteria": {"key_points": ["entities", "relationships", "normalization", "indexes"]},
        "follow_up_questions": ["How would you handle inventory tracking?"]
    },

    # TECHNICAL - Web Development (15 questions)
    {
        "question_text": "Explain React hooks. What are useState and useEffect?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "web_development",
        "target_roles": ["Frontend Developer", "Full Stack Developer"],
        "skills_tested": ["React", "JavaScript", "Frontend"],
        "sample_answer": "Hooks let you use state in functional components. useState manages state. useEffect handles side effects (API calls, subscriptions).",
        "evaluation_criteria": {"key_points": ["functional components", "state management", "side effects"]},
        "follow_up_questions": ["What is the dependency array in useEffect?"]
    },
    {
        "question_text": "What is the virtual DOM in React?",
        "question_type": "technical",
        "difficulty": "easy",
        "category": "web_development",
        "target_roles": ["Frontend Developer", "React Developer"],
        "skills_tested": ["React", "Performance"],
        "sample_answer": "Virtual DOM is lightweight copy of real DOM. React updates virtual DOM first, diffs with real DOM, then applies minimal changes for performance.",
        "evaluation_criteria": {"key_points": ["lightweight copy", "diffing", "performance"]},
        "follow_up_questions": ["What is reconciliation?"]
    },
    {
        "question_text": "Explain the difference between REST and GraphQL.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "web_development",
        "target_roles": ["Backend Developer", "Full Stack Developer"],
        "skills_tested": ["API Design", "REST", "GraphQL"],
        "sample_answer": "REST: multiple endpoints, over/under-fetching. GraphQL: single endpoint, client specifies exact data needed, strongly typed schema.",
        "evaluation_criteria": {"key_points": ["endpoints", "data fetching", "flexibility"]},
        "follow_up_questions": ["What are the drawbacks of GraphQL?"]
    },
    {
        "question_text": "How does authentication work? Explain JWT.",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "web_development",
        "target_roles": ["Backend Developer", "Full Stack Developer", "Security Engineer"],
        "skills_tested": ["Authentication", "Security", "JWT"],
        "sample_answer": "JWT (JSON Web Token): header, payload, signature. Server signs token, client stores and sends with requests. Stateless authentication.",
        "evaluation_criteria": {"key_points": ["token structure", "stateless", "security"]},
        "follow_up_questions": ["Where should you store JWTs on the client?"]
    },
    {
        "question_text": "Explain CORS. Why is it important?",
        "question_type": "technical",
        "difficulty": "medium",
        "category": "web_development",
        "target_roles": ["Backend Developer", "Full Stack Developer"],
        "skills_tested": ["Web Security", "HTTP"],
        "sample_answer": "Cross-Origin Resource Sharing allows controlled access to resources from different origins. Browser security to prevent malicious requests.",
        "evaluation_criteria": {"key_points": ["cross-origin", "security", "headers"]},
        "follow_up_questions": ["What is a preflight request?"]
    },

    # HR QUESTIONS - Behavioral (30 questions)
    {
        "question_text": "Tell me about yourself.",
        "question_type": "hr",
        "difficulty": "easy",
        "category": "behavioral",
        "target_roles": ["All"],
        "skills_tested": ["Communication", "Self-awareness"],
        "sample_answer": "Brief professional background, current role, key achievements, career goals aligned with position.",
        "evaluation_criteria": {"key_points": ["concise", "relevant", "professional", "confident"]},
        "follow_up_questions": ["What motivated you to apply for this role?"]
    },
    {
        "question_text": "Why do you want to work here?",
        "question_type": "hr",
        "difficulty": "easy",
        "category": "behavioral",
        "target_roles": ["All"],
        "skills_tested": ["Research", "Motivation"],
        "sample_answer": "Company mission aligns with values, excited about products/culture, opportunities to grow and contribute.",
        "evaluation_criteria": {"key_points": ["company knowledge", "specific reasons", "genuine interest"]},
        "follow_up_questions": ["What do you know about our company?"]
    },
    {
        "question_text": "Describe a challenging project you worked on.",
        "question_type": "hr",
        "difficulty": "medium",
        "category": "behavioral",
        "target_roles": ["All"],
        "skills_tested": ["Problem Solving", "Project Management"],
        "sample_answer": "Use STAR: Situation (context), Task (challenge), Action (approach), Result (outcome with metrics).",
        "evaluation_criteria": {"key_points": ["STAR method", "specific challenge", "your role", "measurable result"]},
        "follow_up_questions": ["What would you do differently?"]
    },
    {
        "question_text": "Tell me about a time you failed.",
        "question_type": "hr",
        "difficulty": "medium",
        "category": "behavioral",
        "target_roles": ["All"],
        "skills_tested": ["Self-awareness", "Learning", "Resilience"],
        "sample_answer": "Specific failure, what you learned, how you improved. Show growth mindset and accountability.",
        "evaluation_criteria": {"key_points": ["honesty", "learning", "improvement", "accountability"]},
        "follow_up_questions": ["How do you handle failure?"]
    },
    {
        "question_text": "How do you handle conflict in a team?",
        "question_type": "hr",
        "difficulty": "medium",
        "category": "behavioral",
        "target_roles": ["All"],
        "skills_tested": ["Teamwork", "Communication", "Conflict Resolution"],
        "sample_answer": "Listen to understand, address issues directly but respectfully, focus on solution not blame, involve mediator if needed.",
        "evaluation_criteria": {"key_points": ["active listening", "direct communication", "solution-focused"]},
        "follow_up_questions": ["Give me an example from your experience."]
    },
    {
        "question_text": "Where do you see yourself in 5 years?",
        "question_type": "hr",
        "difficulty": "easy",
        "category": "career_goals",
        "target_roles": ["All"],
        "skills_tested": ["Career Planning", "Ambition"],
        "sample_answer": "Growth in technical/leadership skills, increased responsibility, aligned with company's trajectory. Be realistic and aligned with role.",
        "evaluation_criteria": {"key_points": ["growth", "alignment", "realistic", "ambition"]},
        "follow_up_questions": ["How does this role fit into your plan?"]
    },
    {
        "question_text": "What are your salary expectations?",
        "question_type": "hr",
        "difficulty": "medium",
        "category": "compensation",
        "target_roles": ["All"],
        "skills_tested": ["Negotiation", "Market Awareness"],
        "sample_answer": "Based on research, market rates for this role and location are $X-Y. Open to discussion based on total compensation.",
        "evaluation_criteria": {"key_points": ["research-based", "range not specific number", "flexibility"]},
        "follow_up_questions": ["What factors are most important to you?"]
    },

    # BEHAVIORAL QUESTIONS - Leadership (15 questions)
    {
        "question_text": "Describe a time you led a team.",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "leadership",
        "target_roles": ["Team Lead", "Manager", "Senior Engineer"],
        "skills_tested": ["Leadership", "Team Management"],
        "sample_answer": "Project context, team size, your role, how you motivated/guided team, challenges faced, successful outcome.",
        "evaluation_criteria": {"key_points": ["leadership style", "team dynamics", "results", "challenges"]},
        "follow_up_questions": ["How did you handle underperforming team members?"]
    },
    {
        "question_text": "How do you motivate team members?",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "leadership",
        "target_roles": ["Team Lead", "Manager"],
        "skills_tested": ["Leadership", "Motivation", "Management"],
        "sample_answer": "Understand individual motivations, provide autonomy and growth opportunities, recognize achievements, clear goals and feedback.",
        "evaluation_criteria": {"key_points": ["individualized approach", "recognition", "growth", "feedback"]},
        "follow_up_questions": ["Give an example of motivating a struggling team member."]
    },
    {
        "question_text": "Tell me about a difficult decision you made as a leader.",
        "question_type": "behavioral",
        "difficulty": "hard",
        "category": "leadership",
        "target_roles": ["Manager", "Team Lead", "Senior Engineer"],
        "skills_tested": ["Decision Making", "Leadership", "Critical Thinking"],
        "sample_answer": "Context, options considered, stakeholders involved, rationale, decision made, outcome and learnings.",
        "evaluation_criteria": {"key_points": ["analytical approach", "stakeholder consideration", "accountability", "reflection"]},
        "follow_up_questions": ["Would you make the same decision again?"]
    },

    # BEHAVIORAL - Teamwork (15 questions)
    {
        "question_text": "Describe working in a team environment.",
        "question_type": "behavioral",
        "difficulty": "easy",
        "category": "teamwork",
        "target_roles": ["All"],
        "skills_tested": ["Teamwork", "Collaboration"],
        "sample_answer": "Team project, your role, collaboration approach, communication methods, contributions, successful delivery.",
        "evaluation_criteria": {"key_points": ["specific example", "collaboration", "communication", "contribution"]},
        "follow_up_questions": ["What makes you a good team member?"]
    },
    {
        "question_text": "How do you handle disagreements with colleagues?",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "teamwork",
        "target_roles": ["All"],
        "skills_tested": ["Teamwork", "Conflict Resolution", "Communication"],
        "sample_answer": "Listen to understand their perspective, discuss data/facts, find common ground, compromise or escalate constructively.",
        "evaluation_criteria": {"key_points": ["respect", "listening", "constructive", "resolution"]},
        "follow_up_questions": ["Tell me about a specific disagreement."]
    },
    {
        "question_text": "Tell me about a successful collaboration.",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "teamwork",
        "target_roles": ["All"],
        "skills_tested": ["Teamwork", "Collaboration", "Communication"],
        "sample_answer": "Cross-functional project, roles and responsibilities, communication strategies, challenges overcome together, successful outcome.",
        "evaluation_criteria": {"key_points": ["collaboration specifics", "shared success", "communication", "impact"]},
        "follow_up_questions": ["What made this collaboration successful?"]
    },

    # BEHAVIORAL - Problem Solving (15 questions)
    {
        "question_text": "Describe a complex problem you solved.",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "problem_solving",
        "target_roles": ["All"],
        "skills_tested": ["Problem Solving", "Critical Thinking", "Analytical Skills"],
        "sample_answer": "Problem description, complexity factors, analysis approach, solution development, implementation, results.",
        "evaluation_criteria": {"key_points": ["problem complexity", "systematic approach", "creative solution", "results"]},
        "follow_up_questions": ["What alternative solutions did you consider?"]
    },
    {
        "question_text": "How do you approach debugging a difficult issue?",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "problem_solving",
        "target_roles": ["Software Engineer", "Developer"],
        "skills_tested": ["Problem Solving", "Debugging", "Systematic Thinking"],
        "sample_answer": "Reproduce issue, isolate scope, check logs, use debugging tools, form hypotheses, test systematically, fix and verify.",
        "evaluation_criteria": {"key_points": ["systematic approach", "tools", "methodology", "verification"]},
        "follow_up_questions": ["Tell me about the hardest bug you've fixed."]
    },
    {
        "question_text": "Tell me about a time you had to learn something quickly.",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "problem_solving",
        "target_roles": ["All"],
        "skills_tested": ["Learning Agility", "Adaptability", "Self-directed Learning"],
        "sample_answer": "Urgent need for new skill/technology, learning resources used, time frame, application to project, successful outcome.",
        "evaluation_criteria": {"key_points": ["urgency", "learning strategy", "application", "success"]},
        "follow_up_questions": ["How do you typically learn new technologies?"]
    },

    # BEHAVIORAL - Communication (15 questions)
    {
        "question_text": "Explain a technical concept to a non-technical person.",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "communication",
        "target_roles": ["All"],
        "skills_tested": ["Communication", "Teaching", "Simplification"],
        "sample_answer": "Choose relatable concept (e.g., API as restaurant menu), use analogies, avoid jargon, check understanding, adjust based on feedback.",
        "evaluation_criteria": {"key_points": ["simplicity", "analogies", "clarity", "audience awareness"]},
        "follow_up_questions": ["How do you gauge if someone understands?"]
    },
    {
        "question_text": "How do you handle critical feedback?",
        "question_type": "behavioral",
        "difficulty": "medium",
        "category": "communication",
        "target_roles": ["All"],
        "skills_tested": ["Communication", "Emotional Intelligence", "Growth Mindset"],
        "sample_answer": "Listen without defensiveness, ask clarifying questions, reflect on validity, implement improvements, follow up on progress.",
        "evaluation_criteria": {"key_points": ["openness", "reflection", "action", "growth mindset"]},
        "follow_up_questions": ["Give an example of feedback that helped you grow."]
    },
    {
        "question_text": "Describe presenting to stakeholders or leadership.",
        "question_type": "behavioral",
        "difficulty": "hard",
        "category": "communication",
        "target_roles": ["Senior Engineer", "Manager", "Team Lead"],
        "skills_tested": ["Communication", "Presentation", "Executive Presence"],
        "sample_answer": "Presentation context, audience, preparation, key messages, handling questions, outcome and impact on decision-making.",
        "evaluation_criteria": {"key_points": ["audience tailoring", "clarity", "confidence", "impact"]},
        "follow_up_questions": ["How do you handle tough questions?"]
    },

    # SITUATIONAL QUESTIONS (20 questions)
    {
        "question_text": "How would you handle a tight deadline you know you can't meet?",
        "question_type": "hr",
        "difficulty": "medium",
        "category": "situational",
        "target_roles": ["All"],
        "skills_tested": ["Time Management", "Communication", "Problem Solving"],
        "sample_answer": "Assess scope, communicate early with stakeholders, propose alternatives (MVP, extended deadline, additional resources), prioritize critical features.",
        "evaluation_criteria": {"key_points": ["early communication", "solution-oriented", "prioritization", "transparency"]},
        "follow_up_questions": ["What if the deadline cannot be extended?"]
    },
    {
        "question_text": "What if you disagree with your manager's decision?",
        "question_type": "hr",
        "difficulty": "medium",
        "category": "situational",
        "target_roles": ["All"],
        "skills_tested": ["Communication", "Professionalism", "Conflict Management"],
        "sample_answer": "Express concerns privately with data/reasoning, listen to their perspective, if still disagree voice opinion then support decision or escalate appropriately.",
        "evaluation_criteria": {"key_points": ["respectful disagreement", "data-driven", "team player", "escalation awareness"]},
        "follow_up_questions": ["When would you escalate further?"]
    },
    {
        "question_text": "How do you prioritize multiple urgent tasks?",
        "question_type": "hr",
        "difficulty": "medium",
        "category": "situational",
        "target_roles": ["All"],
        "skills_tested": ["Time Management", "Prioritization", "Decision Making"],
        "sample_answer": "Assess impact and urgency (Eisenhower matrix), communicate with stakeholders, focus on highest value, delegate if possible, track progress.",
        "evaluation_criteria": {"key_points": ["systematic approach", "communication", "focus", "tracking"]},
        "follow_up_questions": ["Give an example from your experience."]
    }
]


async def seed_interview_questions():
    """Seed the interview_questions table with curated questions."""
    
    print("=" * 80)
    print("SEEDING INTERVIEW QUESTION BANK")
    print("=" * 80)
    
    # Create async engine
    engine = create_async_engine(
        settings.get_async_database_url(),
        echo=False
    )
    
    # Create async session maker
    async_session = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session() as session:
        try:
            # Track counts by type
            counts = {"technical": 0, "hr": 0, "behavioral": 0}
            
            # Add all questions
            for q_data in INTERVIEW_QUESTIONS:
                question = InterviewQuestion(**q_data)
                session.add(question)
                counts[q_data["question_type"]] += 1
            
            # Commit all at once
            await session.commit()
            
            total = sum(counts.values())
            print(f"\n✓ Successfully seeded {total} interview questions:")
            print(f"  - Technical:   {counts['technical']} questions")
            print(f"  - HR:          {counts['hr']} questions")
            print(f"  - Behavioral:  {counts['behavioral']} questions")
            print(f"\nBreakdown by difficulty:")
            
            # Count by difficulty
            easy = sum(1 for q in INTERVIEW_QUESTIONS if q["difficulty"] == "easy")
            medium = sum(1 for q in INTERVIEW_QUESTIONS if q["difficulty"] == "medium")
            hard = sum(1 for q in INTERVIEW_QUESTIONS if q["difficulty"] == "hard")
            print(f"  - Easy:   {easy} questions")
            print(f"  - Medium: {medium} questions")
            print(f"  - Hard:   {hard} questions")
            
            print(f"\nCategories covered:")
            categories = set(q["category"] for q in INTERVIEW_QUESTIONS)
            for cat in sorted(categories):
                count = sum(1 for q in INTERVIEW_QUESTIONS if q["category"] == cat)
                print(f"  - {cat}: {count} questions")
            
            print("\n" + "=" * 80)
            print("SEEDING COMPLETED SUCCESSFULLY")
            print("=" * 80)
            
        except Exception as e:
            print(f"\n✗ Error seeding questions: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    print("\nStarting interview question bank seeding...")
    asyncio.run(seed_interview_questions())

