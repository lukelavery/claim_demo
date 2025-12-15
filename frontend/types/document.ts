export interface Document {
    id?: number;
    name: string;
    storage_path: string;
    size: number;
    content_type: string;
    created: string;
    file_id: string;
    case_id: string;
    document_category: string;
    processing_status: string;
    ai_suggested_name?: string;
    ai_extracted_date?: string;
    ai_summary?: string;
    ai_confidence_score?: number;
    ai_processed_at?: string;
}

export interface DocumentCategory {
    title: string;
    icon: string;
    description: string;
    backgroundColor: string;
    borderColor: string;
    accentColor: string;
}

export type DocumentCategoryKey =
    | 'court_documents'
    | 'contracts_policies'
    | 'correspondence'
    | 'general_documents';
