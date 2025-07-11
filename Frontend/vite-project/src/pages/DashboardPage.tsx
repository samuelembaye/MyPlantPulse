import { useAuth } from "../context/AuthContext.tsx";
import { Link } from "react-router-dom";
import Dashboard from "../components/Dashboard/Dashboard.tsx";

const DashboardPage = () => {
  const { user } = useAuth();

  return (
    <div className="container mx-auto px-4 py-8">
      {!user ? (
        <h1 className="text-2xl font-bold">
          Please <Link to="/login" className="text-blue-600 underline">log in</Link> to access your Dashboard.
        </h1>
      ) : (
        <Dashboard />
      )}
    </div>
  );
};

export default DashboardPage;