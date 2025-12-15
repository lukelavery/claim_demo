#!/usr/bin/env python3
"""
Quick test to verify AI categorization functionality
"""

import asyncio
from app.services.openai_analysis_service import OpenAIAnalysisService
from app.services.document_processing_service import DocumentProcessingService

async def test_ai_categorization():
    """Test AI-based document categorization"""
    
    # Mock storage service (not needed for this test)
    class MockStorageService:
        pass
    
    # Create services
    doc_service = DocumentProcessingService()
    ai_service = OpenAIAnalysisService(MockStorageService())
    
    # Test different document types
    test_docs = [
        {
            "content": "EMPLOYMENT TRIBUNAL\nClaim No: ET/123456/2021\nClaimant: John Smith\nRespondent: ABC Company Ltd\n\nWITNESS STATEMENT\n\nI, John Smith, make this statement in support of my claim for unfair dismissal...",
            "expected_category": "court_documents"
        },
        {
            "content": "EMPLOYEE HANDBOOK\n\nSection 1: Company Policies\n1.1 Equal Opportunities Policy\n1.2 Disciplinary Procedure\n1.3 Grievance Procedure\n\nAll employees must comply with these policies...",
            "expected_category": "contracts_policies"
        },
        {
            "content": "From: hr@company.com\nTo: john.smith@company.com\nSubject: Meeting Request - Disciplinary Hearing\n\nDear John,\n\nFollowing your recent conduct, we need to arrange a disciplinary hearing...",
            "expected_category": "correspondence"
        },
        {
            "content": "MEETING NOTES\n\nDate: 15th March 2021\nAttendees: John Smith, Sarah Manager\n\nDiscussion points:\n- Project deadlines\n- Performance review\n- Training needs",
            "expected_category": "general_documents"
        }
    ]
    
    print("Testing AI Document Categorization")
    print("=" * 50)
    
    for i, test_doc in enumerate(test_docs, 1):
        try:
            # Analyze document
            result = await ai_service.analyze_document_metadata(
                document_content=test_doc["content"],
                filename=f"test_doc_{i}.txt",
                case_id="test-case-123"
            )
            
            print(f"\nTest Document {i}:")
            print(f"Content preview: {test_doc['content'][:50]}...")
            print(f"Expected category: {test_doc['expected_category']}")
            print(f"AI suggested name: {result.get('suggested_name', 'N/A')}")
            print(f"AI category: {result.get('category', 'N/A')}")
            print(f"Confidence: {result.get('confidence', 0):.2f}")
            print(f"Summary: {result.get('summary', 'N/A')[:100]}...")
            
            # Check if category matches expectation
            if result.get('category') == test_doc['expected_category']:
                print("✅ Category matches expectation!")
            else:
                print("❌ Category mismatch")
            
        except Exception as e:
            print(f"❌ Error analyzing document {i}: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Test completed!")

if __name__ == "__main__":
    asyncio.run(test_ai_categorization())