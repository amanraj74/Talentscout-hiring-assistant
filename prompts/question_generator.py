"""
Technical Question Generator
Generates relevant technical questions based on candidate's tech stack
"""

from typing import List, Dict
from config.settings import settings


class QuestionGenerator:
    """Generates tech-specific interview questions"""
    
    # Comprehensive question bank by technology
    QUESTION_BANK = {
        # Programming Languages
        "Python": [
            "Explain the difference between list and tuple in Python. When would you use each?",
            "What are Python decorators and how have you used them in your projects?",
            "How does Python's garbage collection work?",
            "Explain the Global Interpreter Lock (GIL) and its impact on multi-threading.",
            "What are generators in Python and what advantages do they provide?"
        ],
        "JavaScript": [
            "Explain the difference between var, let, and const in JavaScript.",
            "What is closure in JavaScript? Provide a practical use case.",
            "How does the event loop work in JavaScript?",
            "Explain promises and async/await. Which do you prefer and why?",
            "What are the differences between == and === in JavaScript?"
        ],
        "Java": [
            "Explain the difference between abstract classes and interfaces in Java.",
            "What is the Java Memory Model and how does garbage collection work?",
            "Describe the concept of multithreading in Java and common synchronization mechanisms.",
            "What are Java Streams and how do they improve code readability?",
            "Explain the SOLID principles with examples."
        ],
        "C++": [
            "Explain the difference between pointers and references in C++.",
            "What is RAII and why is it important in C++?",
            "Describe the difference between stack and heap memory allocation.",
            "What are smart pointers and when should you use them?",
            "Explain virtual functions and polymorphism in C++."
        ],
        "Go": [
            "Explain goroutines and how they differ from threads.",
            "What are channels in Go and how do they facilitate communication?",
            "How does Go handle error handling compared to exceptions?",
            "Describe the Go memory model and garbage collection.",
            "What are interfaces in Go and how do they enable polymorphism?"
        ],
        
        # Web Frameworks
        "React": [
            "Explain the virtual DOM and how React uses it for performance.",
            "What are React Hooks? Name some you've used and their purposes.",
            "Describe the component lifecycle in React.",
            "How do you manage state in large React applications?",
            "What is the difference between controlled and uncontrolled components?"
        ],
        "React.js": [
            "Explain the virtual DOM and how React uses it for performance.",
            "What are React Hooks? Name some you've used and their purposes.",
            "How do you handle side effects in React functional components?",
            "Explain Context API vs Redux for state management.",
            "What are React keys and why are they important?"
        ],
        "Angular": [
            "Explain the architecture of an Angular application.",
            "What are Angular directives? Describe different types.",
            "How does change detection work in Angular?",
            "Explain dependency injection in Angular.",
            "What are Observables and how does Angular use RxJS?"
        ],
        "Vue": [
            "Explain the Vue component lifecycle hooks.",
            "What is the difference between v-if and v-show?",
            "How does Vue's reactivity system work?",
            "Explain Vuex and when you would use it.",
            "What are computed properties vs methods in Vue?"
        ],
        "Django": [
            "Explain Django's MVT architecture.",
            "How does Django ORM work? What are querysets?",
            "Describe Django middleware and provide use cases.",
            "How do you handle authentication and authorization in Django?",
            "Explain Django signals and when to use them."
        ],
        "Flask": [
            "How does Flask differ from Django?",
            "Explain Flask's application context and request context.",
            "How do you structure a large Flask application?",
            "Describe Flask blueprints and their benefits.",
            "How do you handle database connections in Flask?"
        ],
        "Node.js": [
            "Explain Node.js event-driven architecture.",
            "What is the difference between process.nextTick() and setImmediate()?",
            "How do you handle errors in Node.js applications?",
            "Explain streams in Node.js and their types.",
            "What are middleware functions in Express.js?"
        ],
        "Express.js": [
            "How does Express.js handle routing?",
            "Explain middleware in Express and the order of execution.",
            "How do you handle errors in Express applications?",
            "Describe different HTTP methods and their purposes.",
            "How do you implement authentication in Express?"
        ],
        
        # Databases
        "MongoDB": [
            "Explain the difference between SQL and NoSQL databases.",
            "What are MongoDB indexes and why are they important?",
            "Describe the aggregation pipeline in MongoDB.",
            "How do you design schema in MongoDB for optimal performance?",
            "Explain sharding and replication in MongoDB."
        ],
        "PostgreSQL": [
            "Explain ACID properties in PostgreSQL.",
            "What are indexes and how do they improve query performance?",
            "Describe different types of joins in SQL.",
            "How do you optimize slow queries in PostgreSQL?",
            "Explain database normalization and its forms."
        ],
        "MySQL": [
            "Explain the difference between MyISAM and InnoDB storage engines.",
            "What are transactions and how do you use them?",
            "Describe different types of indexes in MySQL.",
            "How do you prevent SQL injection attacks?",
            "Explain database replication in MySQL."
        ],
        "Redis": [
            "What is Redis and what are its primary use cases?",
            "Explain different Redis data structures.",
            "How does Redis persistence work?",
            "What is caching and how do you implement cache invalidation?",
            "Describe Redis pub/sub mechanism."
        ],
        
        # Cloud & DevOps
        "AWS": [
            "Explain the difference between EC2, ECS, and Lambda.",
            "What is S3 and what are its storage classes?",
            "How do you secure AWS resources using IAM?",
            "Describe VPC and its components.",
            "What is the difference between horizontal and vertical scaling?"
        ],
        "Docker": [
            "Explain the difference between Docker images and containers.",
            "What is a Dockerfile and what are its key instructions?",
            "How do you optimize Docker image size?",
            "Explain Docker networking and different network types.",
            "What is Docker Compose and when do you use it?"
        ],
        "Kubernetes": [
            "Explain Kubernetes architecture (master and worker nodes).",
            "What are Pods, Services, and Deployments in Kubernetes?",
            "How does Kubernetes handle service discovery?",
            "Describe horizontal pod autoscaling.",
            "What is a ConfigMap and Secret in Kubernetes?"
        ],
        "Git": [
            "Explain the difference between merge and rebase.",
            "What is a pull request and what's your review process?",
            "How do you resolve merge conflicts?",
            "Describe Git branching strategies you've used.",
            "What is the difference between reset, revert, and checkout?"
        ],
        
        # Machine Learning / AI
        "TensorFlow": [
            "Explain the difference between TensorFlow and PyTorch.",
            "What are tensors and computational graphs?",
            "How do you prevent overfitting in neural networks?",
            "Describe the backpropagation algorithm.",
            "What are activation functions and which ones have you used?"
        ],
        "PyTorch": [
            "Explain PyTorch's dynamic computation graph.",
            "What is the difference between torch.tensor and torch.Tensor?",
            "How do you implement custom layers in PyTorch?",
            "Describe data loaders and datasets in PyTorch.",
            "How do you move models between CPU and GPU?"
        ],
        "Scikit-learn": [
            "Explain the difference between supervised and unsupervised learning.",
            "What is cross-validation and why is it important?",
            "Describe different classification algorithms you've used.",
            "How do you handle imbalanced datasets?",
            "What is feature engineering and why is it crucial?"
        ],
        
        # Mobile Development
        "React Native": [
            "How does React Native differ from React?",
            "Explain the bridge between JavaScript and native code.",
            "What are some performance optimization techniques in React Native?",
            "How do you handle platform-specific code?",
            "Describe the navigation solutions you've used."
        ],
        "Flutter": [
            "Explain the widget tree in Flutter.",
            "What is the difference between StatefulWidget and StatelessWidget?",
            "How does Flutter achieve cross-platform compatibility?",
            "Describe state management solutions in Flutter.",
            "What is the Flutter rendering pipeline?"
        ],
    }
    
    # Generic questions for technologies not in the bank
    GENERIC_QUESTIONS = [
        "What are the key features of {tech} that you find most valuable?",
        "Describe a challenging problem you solved using {tech}.",
        "How do you stay updated with {tech} best practices and new features?",
        "What are some common pitfalls when working with {tech}?",
        "Can you explain a recent project where you used {tech} extensively?"
    ]
    
    @classmethod
    def generate_questions(cls, tech_stack: List[str], max_questions: int = None) -> List[Dict[str, str]]:
        """
        Generate technical questions based on tech stack
        
        Args:
            tech_stack: List of technologies
            max_questions: Maximum questions to generate (default from settings)
            
        Returns:
            List of question dictionaries with 'technology' and 'question' keys
        """
        if max_questions is None:
            max_questions = settings.MAX_QUESTIONS_PER_TECH
        
        questions = []
        questions_per_tech = max(1, max_questions // len(tech_stack))
        
        for tech in tech_stack:
            # Normalize technology name
            tech_normalized = cls._normalize_tech_name(tech)
            
            # Get questions from bank or generate generic ones
            tech_questions = cls.QUESTION_BANK.get(
                tech_normalized,
                [q.format(tech=tech) for q in cls.GENERIC_QUESTIONS]
            )
            
            # Select questions (rotate through bank)
            selected = tech_questions[:questions_per_tech]
            
            for question in selected:
                questions.append({
                    'technology': tech,
                    'question': question
                })
                
                if len(questions) >= max_questions:
                    return questions
        
        # Ensure we have at least max_questions
        while len(questions) < max_questions and tech_stack:
            tech = tech_stack[len(questions) % len(tech_stack)]
            tech_normalized = cls._normalize_tech_name(tech)
            bank = cls.QUESTION_BANK.get(tech_normalized, cls.GENERIC_QUESTIONS)
            idx = len([q for q in questions if q['technology'] == tech])
            
            if idx < len(bank):
                question_text = bank[idx]
                if '{tech}' in question_text:
                    question_text = question_text.format(tech=tech)
                
                questions.append({
                    'technology': tech,
                    'question': question_text
                })
        
        return questions[:max_questions]
    
    @staticmethod
    def _normalize_tech_name(tech: str) -> str:
        """Normalize technology names for lookup"""
        # Handle common variations
        tech_lower = tech.lower().strip()
        
        mappings = {
            'react.js': 'React.js',
            'reactjs': 'React.js',
            'react': 'React',
            'node.js': 'Node.js',
            'nodejs': 'Node.js',
            'node': 'Node.js',
            'express.js': 'Express.js',
            'expressjs': 'Express.js',
            'express': 'Express.js',
            'vue.js': 'Vue',
            'vuejs': 'Vue',
            'postgresql': 'PostgreSQL',
            'postgres': 'PostgreSQL',
            'tf': 'TensorFlow',
            'tensorflow': 'TensorFlow',
            'sklearn': 'Scikit-learn',
            'scikit': 'Scikit-learn',
        }
        
        return mappings.get(tech_lower, tech.title())
