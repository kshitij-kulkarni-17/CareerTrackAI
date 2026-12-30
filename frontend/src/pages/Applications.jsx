
import { BriefcaseBusiness } from "lucide-react";
import PlaceholderPage from "../components/ui/PlaceholderPage";

function Applications() {
  return (
    <PlaceholderPage
      title="Job Applications"
      description="Track, organize and manage your job applications."
      icon={BriefcaseBusiness}
      message="Job creation, editing, deletion, server-side filtering and pagination will be integrated with the Django REST API."
    />
  );
}

export default Applications;
