
import { FileText } from "lucide-react";
import PlaceholderPage from "../components/ui/PlaceholderPage";

function Resumes() {
  return (
    <PlaceholderPage
      title="Resumes"
      description="Upload and manage your professional resumes."
      icon={FileText}
      message="Resume upload, PDF text extraction and resume management will be implemented in the resume development phase."
    />
  );
}

export default Resumes;
