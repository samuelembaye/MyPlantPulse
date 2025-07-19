const Footer = () => {
  const currentYear = new Date().getFullYear();

    return (
        <div >
            <p className="text-xs italic">© {currentYear} All rights reserved.</p>
        </div>
    )
}

export default Footer;