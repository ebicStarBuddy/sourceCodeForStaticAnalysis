import java.io.Writer;
import org.eclipse.jdt.core.dom.ASTNode;
import org.eclipse.jdt.core.dom.IVariableBinding;
import org.eclipse.jdt.core.dom.ITypeBinding;
import org.eclipse.jdt.core.dom.VariableDeclarationFragment;
import org.eclipse.jdt.core.dom.VariableDeclarationStatement;
import org.eclipse.jdt.core.dom.Type;

/**
 * Visitor to detect and extract information about Java's local variable
 * type inference (the 'var' keyword, introduced in Java 10/11).
 *
 * This version is modified to focus on "package patterns," extracting
 * the fully qualified package name of the inferred type.
 */
public class TypeInferenceVisitor extends AbstractVisitor {

    // Define the pattern name to match the string used in the Python script
    public static final String PATTERN_NAME = "typeinference";

    public TypeInferenceVisitor(Writer writer) {
        super(writer);
    }

    /**
     * Helper method to get the fully qualified package name from a TypeBinding.
     * This is used to track "package patterns."
     *
     * @param binding The ITypeBinding to resolve.
     * @return The qualified name of the package, or "DefaultPackage" if it's
     * in the unnamed package, or "UnknownPackage" if resolution fails.
     */
    private String getQualifiedPackageName(ITypeBinding binding) {
        if (binding != null && binding.getPackage() != null) {
            String packageName = binding.getPackage().getName();
            // Handle the default package (unnamed package) case
            return packageName.isEmpty() ? "DefaultPackage" : packageName;
        }
        return "UnknownPackage";
    }

    /**
     * Overrides the visit method for VariableDeclarationStatement.
     * This is the AST node that holds a 'var' declaration.
     */
    @Override
    public boolean visit(VariableDeclarationStatement node) {
        Type type = node.getType();

        // Check if the type is the 'var' keyword.
        if (type.isSimpleType() && type.toString().equals("var")) {

            int lineNumber = Unit.getLineNumber(node.getStartPosition());

            // Get the container (method, constructor, initializer block)
            String containerName = GetEnclosingContainerName(node);

            // Iterate through fragments (since one statement can declare multiple variables)
            for (Object fragmentObj : node.fragments()) {
                VariableDeclarationFragment fragment = (VariableDeclarationFragment) fragmentObj;

                // Get the binding of the variable declaration
                IVariableBinding binding = fragment.resolveBinding();

                if (binding != null) {
                    ITypeBinding inferredTypeBinding = binding.getType();

                    // --- Modified to extract the Package Name for "package patterns" ---
                    String inferredPackage = getQualifiedPackageName(inferredTypeBinding);

                    // Output format: lineNumber:container:inferred_package_name
                    if (containerName != null) {
                        String outputLine = lineNumber + ":" +
                                            containerName + ":" +
                                            inferredPackage;

                        // Example output: 12:myMethod(String):java.util
                        WriteLine(outputLine);
                    }
                }
            }
        }

        return true;
    }
}