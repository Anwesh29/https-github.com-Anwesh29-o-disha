# Report Generation Engine: WeasyPrint

## Decision Rationale

This project uses **WeasyPrint** for PDF report generation instead of ReportLab. This decision was made for the following reasons:

### Why WeasyPrint over ReportLab?

1. **Template-Based Approach**: WeasyPrint allows us to use HTML/CSS templates with Jinja2, making report design more flexible and maintainable. Designers can work with familiar web technologies.

2. **Separation of Concerns**: HTML templates separate presentation logic from business logic, making it easier to update report layouts without changing Python code.

3. **Rich Formatting**: CSS support provides powerful styling capabilities, responsive layouts, and modern design patterns that would require more code in ReportLab.

4. **Easier Maintenance**: Non-developers can modify report templates without needing Python knowledge.

5. **Consistent Rendering**: WeasyPrint produces high-quality PDF output that closely matches the HTML/CSS preview.

### Trade-offs

- **Dependencies**: WeasyPrint requires additional system libraries (Cairo, Pango) which may complicate deployment.
- **Performance**: For very high-volume generation, ReportLab's programmatic approach might be faster.
- **Fine Control**: ReportLab provides more granular control over PDF internals.

### When to Consider ReportLab

If your use case requires:
- Extremely high-volume PDF generation (>10,000 reports/day)
- Programmatic generation of highly dynamic layouts
- Minimal deployment dependencies
- Direct PDF manipulation features

Then consider switching to ReportLab and implementing the generators in `backend/services/report_generator.py` using ReportLab's API.

### Current Implementation

The report generation service (`backend/services/report_generator.py`) uses:
- **WeasyPrint**: For PDF generation from HTML templates
- **Jinja2**: For HTML template rendering
- **Pandas**: For Excel report generation

Templates are located in `backend/templates/reports/`.

### Future Considerations

If WeasyPrint becomes a deployment bottleneck:
1. Add a flag to `config.py` to select the PDF engine
2. Implement parallel ReportLab-based generators
3. Use factory pattern to switch between engines based on configuration

---

**Last Updated**: October 2025
**Decision Owner**: Development Team

